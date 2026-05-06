from database.db_connection import db
from models.user import User
from models.course import Course
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from collections import defaultdict
from datetime import datetime, timedelta


class Recommender:
    """ML-powered intelligent course recommendation engine"""

    @staticmethod
    def get_mood_based_recommendations(user_id, limit=6):
        """Get course recommendations based on user's current mood"""
        # Get user's latest mood
        mood_data = User.get_latest_mood(user_id)

        if not mood_data:
            # Default to curious if no mood recorded
            mood_state = 'curious'
        else:
            mood_state = mood_data['mood_state']

        # Get courses matching the mood
        query = """
            SELECT 
                c.*,
                cat.category_name,
                cat.icon as category_icon,
                cm.relevance_score,
                cs.total_modules,
                cs.total_lessons
            FROM course_moods cm
            JOIN courses c ON cm.course_id = c.course_id
            JOIN categories cat ON c.category_id = cat.category_id
            LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
            LEFT JOIN enrollments e ON c.course_id = e.course_id AND e.user_id = %s
            WHERE cm.mood_state = %s 
            AND c.is_active = TRUE
            AND e.enrollment_id IS NULL
            ORDER BY cm.relevance_score DESC, RAND(), c.rating DESC
            LIMIT %s
        """

        courses = db.execute_query(query, (user_id, mood_state, limit), fetch=True)

        # If no mood-specific courses, get diverse popular courses
        if not courses:
            query_fallback = """
                SELECT 
                    c.*,
                    cat.category_name,
                    cat.icon as category_icon,
                    cs.total_modules,
                    cs.total_lessons
                FROM courses c
                JOIN categories cat ON c.category_id = cat.category_id
                LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
                LEFT JOIN enrollments e ON c.course_id = e.course_id AND e.user_id = %s
                WHERE c.is_active = TRUE
                AND e.enrollment_id IS NULL
                ORDER BY RAND(), c.rating DESC
                LIMIT %s
            """
            courses = db.execute_query(query_fallback, (user_id, limit), fetch=True)

        # Save recommendations
        if courses:
            Recommender._save_recommendations(user_id, [c['course_id'] for c in courses], 'mood_based')

        return {
            'mood': mood_state,
            'courses': courses
        }

    @staticmethod
    def get_history_based_recommendations(user_id, limit=6):
        """Get recommendations based on viewing history and enrollments"""
        # Get user's enrolled courses to understand preferences
        query = """
            SELECT 
                c.category_id,
                c.difficulty_level,
                c.course_id,
                GROUP_CONCAT(DISTINCT ct.tag_name) as tags,
                MAX(e.enrolled_at) as last_enrolled
            FROM enrollments e
            JOIN courses c ON e.course_id = c.course_id
            LEFT JOIN course_tags ct ON c.course_id = ct.course_id
            WHERE e.user_id = %s
            GROUP BY c.course_id, c.category_id, c.difficulty_level
            ORDER BY last_enrolled DESC
            LIMIT 10
        """

        history = db.execute_query(query, (user_id,), fetch=True)

        if not history:
            # If no enrollments, check viewing history
            query_view = """
                SELECT 
                    c.category_id,
                    c.difficulty_level,
                    c.course_id,
                    GROUP_CONCAT(DISTINCT ct.tag_name) as tags,
                    MAX(vh.viewed_at) as last_viewed
                FROM viewing_history vh
                JOIN courses c ON vh.course_id = c.course_id
                LEFT JOIN course_tags ct ON c.course_id = ct.course_id
                WHERE vh.user_id = %s
                GROUP BY c.course_id, c.category_id, c.difficulty_level
                ORDER BY last_viewed DESC
                LIMIT 10
            """
            history = db.execute_query(query_view, (user_id,), fetch=True)

        if not history:
            # If no history at all, return diverse popular courses with randomization
            query_diverse = """
                SELECT 
                    c.*,
                    cat.category_name,
                    cat.icon as category_icon,
                    cs.total_modules,
                    cs.total_lessons
                FROM courses c
                JOIN categories cat ON c.category_id = cat.category_id
                LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
                LEFT JOIN enrollments e ON c.course_id = e.course_id AND e.user_id = %s
                WHERE c.is_active = TRUE
                AND e.enrollment_id IS NULL
                ORDER BY RAND(), c.rating DESC
                LIMIT %s
            """
            return db.execute_query(query_diverse, (user_id, limit), fetch=True)

        # Extract categories, tags, and enrolled course IDs
        categories = set()
        tags = set()
        difficulties = set()
        enrolled_ids = set()

        for item in history:
            if item['category_id']:
                categories.add(item['category_id'])
            if item['difficulty_level']:
                difficulties.add(item['difficulty_level'])
            if item['course_id']:
                enrolled_ids.add(item['course_id'])
            if item['tags']:
                tags.update(item['tags'].split(','))

        # Build WHERE conditions for IN clauses
        category_condition = f"c.category_id IN ({','.join(['%s'] * len(categories))})" if categories else "1=1"
        difficulty_condition = f"c.difficulty_level IN ({','.join(['%s'] * len(difficulties))})" if difficulties else "1=1"
        tag_condition = f"ct.tag_name IN ({','.join(['%s'] * len(tags))})" if tags else "1=0"

        # Find similar courses
        query = f"""
            SELECT DISTINCT
                c.*,
                cat.category_name,
                cat.icon as category_icon,
                cs.total_modules,
                cs.total_lessons,
                (
                    CASE WHEN {category_condition} THEN 2 ELSE 0 END +
                    CASE WHEN {difficulty_condition} THEN 1 ELSE 0 END +
                    (SELECT COUNT(*) FROM course_tags ct WHERE ct.course_id = c.course_id AND ({tag_condition}))
                ) as relevance_score
            FROM courses c
            JOIN categories cat ON c.category_id = cat.category_id
            LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
            LEFT JOIN enrollments e ON c.course_id = e.course_id AND e.user_id = %s
            WHERE c.is_active = TRUE
            AND e.enrollment_id IS NULL
            HAVING relevance_score > 0
            ORDER BY relevance_score DESC, RAND(), c.rating DESC
            LIMIT %s
        """

        params = list(categories) + list(difficulties) + list(tags) + [user_id, limit]
        courses = db.execute_query(query, tuple(params), fetch=True)

        # Save recommendations
        if courses:
            Recommender._save_recommendations(user_id, [c['course_id'] for c in courses], 'history_based')

        return courses

    @staticmethod
    def get_popular_courses(user_id, limit=6):
        """Get popular courses user hasn't enrolled in"""
        query = """
            SELECT 
                c.*,
                cat.category_name,
                cat.icon as category_icon,
                cs.total_modules,
                cs.total_lessons
            FROM courses c
            JOIN categories cat ON c.category_id = cat.category_id
            LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
            LEFT JOIN enrollments e ON c.course_id = e.course_id AND e.user_id = %s
            WHERE c.is_active = TRUE
            AND e.enrollment_id IS NULL
            ORDER BY RAND(), c.total_enrollments DESC, c.rating DESC
            LIMIT %s
        """

        courses = db.execute_query(query, (user_id, limit), fetch=True)

        # Save recommendations
        if courses:
            Recommender._save_recommendations(user_id, [c['course_id'] for c in courses], 'popularity')

        return courses

    @staticmethod
    def get_similar_courses(course_id, user_id=None, limit=4):
        """Get courses similar to a given course"""
        # Get the source course details
        source_course = Course.get_course_by_id(course_id)
        if not source_course:
            return []

        # Get tags for the source course
        source_tags = Course.get_course_tags(course_id)

        # Find similar courses based on category, difficulty, and tags
        query = """
            SELECT DISTINCT
                c.*,
                cat.category_name,
                cat.icon as category_icon,
                cs.total_modules,
                cs.total_lessons,
                (
                    CASE WHEN c.category_id = %s THEN 3 ELSE 0 END +
                    CASE WHEN c.difficulty_level = %s THEN 2 ELSE 0 END +
                    (SELECT COUNT(*) FROM course_tags ct WHERE ct.course_id = c.course_id AND ct.tag_name IN ({}))
                ) as similarity_score
            FROM courses c
            JOIN categories cat ON c.category_id = cat.category_id
            LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
            WHERE c.course_id != %s
            AND c.is_active = TRUE
            HAVING similarity_score > 0
            ORDER BY similarity_score DESC, c.rating DESC
            LIMIT %s
        """.format(','.join(['%s'] * len(source_tags)) if source_tags else 'NULL')

        params = [source_course['category_id'], source_course['difficulty_level']] + source_tags + [course_id, limit]

        return db.execute_query(query, tuple(params), fetch=True)

    @staticmethod
    def get_collaborative_filtering_recommendations(user_id, limit=6):
        """Get recommendations using collaborative filtering - users like you also enrolled in"""
        # Find similar users based on course enrollments
        query_similar_users = """
            SELECT 
                e2.user_id,
                COUNT(DISTINCT e1.course_id) as common_courses,
                GROUP_CONCAT(DISTINCT e1.course_id) as shared_course_ids
            FROM enrollments e1
            JOIN enrollments e2 ON e1.course_id = e2.course_id 
                AND e2.user_id != %s
            WHERE e1.user_id = %s
            GROUP BY e2.user_id
            HAVING common_courses >= 1
            ORDER BY common_courses DESC
            LIMIT 20
        """

        similar_users = db.execute_query(query_similar_users, (user_id, user_id), fetch=True)

        if not similar_users:
            # No similar users found, return diverse popular courses
            query_fallback = """
                SELECT 
                    c.*,
                    cat.category_name,
                    cat.icon as category_icon,
                    cs.total_modules,
                    cs.total_lessons
                FROM courses c
                JOIN categories cat ON c.category_id = cat.category_id
                LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
                LEFT JOIN enrollments e ON c.course_id = e.course_id AND e.user_id = %s
                WHERE c.is_active = TRUE
                AND e.enrollment_id IS NULL
                ORDER BY RAND(), c.total_enrollments DESC
                LIMIT %s
            """
            return db.execute_query(query_fallback, (user_id, limit), fetch=True)

        # Get courses that similar users enrolled in but current user hasn't
        similar_user_ids = [u['user_id'] for u in similar_users]

        query_recommended_courses = """
            SELECT 
                c.*,
                cat.category_name,
                cat.icon as category_icon,
                cs.total_modules,
                cs.total_lessons,
                COUNT(DISTINCT e.user_id) as enrolled_by_similar_users,
                GROUP_CONCAT(DISTINCT u.first_name SEPARATOR ', ') as similar_user_names
            FROM enrollments e
            JOIN courses c ON e.course_id = c.course_id
            JOIN categories cat ON c.category_id = cat.category_id
            LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
            LEFT JOIN users u ON e.user_id = u.user_id
            WHERE e.user_id IN ({})
            AND c.is_active = TRUE
            AND c.course_id NOT IN (
                SELECT course_id FROM enrollments WHERE user_id = %s
            )
            GROUP BY c.course_id
            ORDER BY RAND(), enrolled_by_similar_users DESC, c.rating DESC
            LIMIT %s
        """.format(','.join(['%s'] * len(similar_user_ids)))

        params = similar_user_ids + [user_id, limit]
        courses = db.execute_query(query_recommended_courses, tuple(params), fetch=True)

        # Save recommendations
        if courses:
            Recommender._save_recommendations(user_id, [c['course_id'] for c in courses], 'collaborative')

        return courses

    @staticmethod
    def get_explanation_for_recommendation(user_id, course_id, recommendation_type):
        """Generate human-readable explanation for why a course is recommended"""
        explanations = []

        # Get course details
        course = Course.get_course_by_id(course_id)
        if not course:
            return "This course matches your interests."

        if recommendation_type == 'mood_based':
            # Get user's current mood
            mood_data = User.get_latest_mood(user_id)
            mood = mood_data['mood_state'] if mood_data else 'curious'

            mood_descriptions = {
                'curious': '🤔 You\'re feeling curious - this course will spark your interest',
                'motivated': '💪 You\'re motivated - this course will challenge you',
                'tired': '😌 You\'re tired - this course offers relaxed learning',
                'focused': '🎯 You\'re focused - this course requires concentration',
                'creative': '🎨 You\'re feeling creative - this course encourages creativity'
            }

            explanations.append(mood_descriptions.get(mood, 'This matches your current mood'))

        elif recommendation_type == 'collaborative':
            # Find how many similar users enrolled
            query = """
                SELECT COUNT(DISTINCT e2.user_id) as similar_users
                FROM enrollments e1
                JOIN enrollments e2 ON e1.course_id = e2.course_id
                WHERE e1.user_id = %s
                AND e2.user_id != %s
                AND e2.user_id IN (
                    SELECT e3.user_id FROM enrollments e3
                    WHERE e3.course_id = %s
                )
            """
            result = db.execute_query(query, (user_id, user_id, course_id), fetch=True)
            if result and result[0]['similar_users'] > 0:
                count = result[0]['similar_users']
                explanations.append(f'👥 {count} learners with similar interests enrolled in this')

        elif recommendation_type == 'history_based':
            # Check category match
            query = """
                SELECT DISTINCT cat.category_name
                FROM enrollments e
                JOIN courses c ON e.course_id = c.course_id
                JOIN categories cat ON c.category_id = cat.category_id
                WHERE e.user_id = %s
                AND cat.category_id = (
                    SELECT category_id FROM courses WHERE course_id = %s
                )
                LIMIT 1
            """
            result = db.execute_query(query, (user_id, course_id), fetch=True)
            if result:
                explanations.append(f'📚 Based on your interest in {result[0]["category_name"]}')

            # Check difficulty progression
            if course['difficulty_level']:
                explanations.append(f'📊 {course["difficulty_level"].title()} level matches your learning stage')

        elif recommendation_type == 'popularity':
            if course['total_enrollments'] > 100:
                explanations.append(f'⭐ {course["total_enrollments"]}+ students enrolled')
            if course['rating'] and course['rating'] >= 4.5:
                explanations.append(f'🌟 Highly rated ({course["rating"]}/5.0)')

        # Add rating if high
        if course['rating'] and course['rating'] >= 4.0 and recommendation_type != 'popularity':
            explanations.append(f'Rating: {course["rating"]}/5.0')

        return ' • '.join(explanations) if explanations else 'Recommended for you'

    @staticmethod
    def generate_learning_path(user_id, target_category_id=None, target_skill=None, max_courses=6):
        """Generate a personalized learning path with smart course sequencing"""
        # Get user's current skill level and completed courses
        completed_query = """
            SELECT c.course_id, c.category_id, c.difficulty_level
            FROM enrollments e
            JOIN courses c ON e.course_id = c.course_id
            WHERE e.user_id = %s AND e.progress_percentage >= 80
        """
        completed = db.execute_query(completed_query, (user_id,), fetch=True)

        # Determine user's skill level per category
        skill_levels = defaultdict(lambda: 'beginner')
        for course in completed:
            cat_id = course['category_id']
            if course['difficulty_level'] == 'advanced':
                skill_levels[cat_id] = 'advanced'
            elif course['difficulty_level'] == 'intermediate' and skill_levels[cat_id] == 'beginner':
                skill_levels[cat_id] = 'intermediate'

        # Build learning path
        learning_path = []

        if target_category_id:
            # Category-focused path
            current_level = skill_levels.get(target_category_id, 'beginner')

            # Define progression
            if current_level == 'beginner':
                difficulty_sequence = ['beginner', 'beginner', 'intermediate', 'intermediate', 'advanced', 'advanced']
            elif current_level == 'intermediate':
                difficulty_sequence = ['intermediate', 'intermediate', 'advanced', 'advanced', 'advanced']
            else:
                difficulty_sequence = ['advanced', 'advanced', 'advanced', 'advanced']

            # Collect available courses to avoid duplicates
            used_course_ids = set()

            for idx in range(max_courses):
                # Try to find course at appropriate difficulty
                difficulty = difficulty_sequence[min(idx, len(difficulty_sequence) - 1)]

                query = """
                    SELECT c.*, cat.category_name, cat.icon as category_icon,
                           cs.total_modules, cs.total_lessons
                    FROM courses c
                    JOIN categories cat ON c.category_id = cat.category_id
                    LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
                    LEFT JOIN enrollments e ON c.course_id = e.course_id AND e.user_id = %s
                    WHERE c.category_id = %s
                    AND c.difficulty_level = %s
                    AND c.is_active = TRUE
                    AND e.enrollment_id IS NULL
                    ORDER BY c.rating DESC, c.total_enrollments DESC
                    LIMIT 5
                """
                courses = db.execute_query(query, (user_id, target_category_id, difficulty), fetch=True)

                # Find first course not already in path
                course_added = False
                if courses:
                    for course in courses:
                        if course['course_id'] not in used_course_ids:
                            course['path_position'] = idx + 1
                            course['path_reason'] = Recommender._get_path_reason(idx, difficulty, max_courses)
                            learning_path.append(course)
                            used_course_ids.add(course['course_id'])
                            course_added = True
                            break

                # If no course found at this difficulty, try any difficulty
                if not course_added:
                    query = """
                        SELECT c.*, cat.category_name, cat.icon as category_icon,
                               cs.total_modules, cs.total_lessons
                        FROM courses c
                        JOIN categories cat ON c.category_id = cat.category_id
                        LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
                        LEFT JOIN enrollments e ON c.course_id = e.course_id AND e.user_id = %s
                        WHERE c.category_id = %s
                        AND c.is_active = TRUE
                        AND e.enrollment_id IS NULL
                        ORDER BY c.rating DESC, c.total_enrollments DESC
                        LIMIT 5
                    """
                    courses = db.execute_query(query, (user_id, target_category_id), fetch=True)

                    if courses:
                        for course in courses:
                            if course['course_id'] not in used_course_ids:
                                course['path_position'] = idx + 1
                                course['path_reason'] = f"Highly rated course in your chosen path"
                                learning_path.append(course)
                                used_course_ids.add(course['course_id'])
                                break

        else:
            # General skill-building path
            # Start with user's preferred categories
            query = """
                SELECT category_id, COUNT(*) as interest_score
                FROM enrollments e
                JOIN courses c ON e.course_id = c.course_id
                WHERE e.user_id = %s
                GROUP BY category_id
                ORDER BY interest_score DESC
                LIMIT 1
            """
            preferred = db.execute_query(query, (user_id,), fetch=True)

            if preferred:
                # Build path in preferred category
                return Recommender.generate_learning_path(user_id, preferred[0]['category_id'], None, max_courses)
            else:
                # New user - suggest foundational courses
                query = """
                    SELECT c.*, cat.category_name, cat.icon as category_icon,
                           cs.total_modules, cs.total_lessons
                    FROM courses c
                    JOIN categories cat ON c.category_id = cat.category_id
                    LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
                    WHERE c.difficulty_level = 'beginner'
                    AND c.is_active = TRUE
                    AND c.total_enrollments > 50
                    ORDER BY c.rating DESC, c.total_enrollments DESC
                    LIMIT %s
                """
                courses = db.execute_query(query, (max_courses,), fetch=True)

                for idx, course in enumerate(courses):
                    course['path_position'] = idx + 1
                    course['path_reason'] = 'Foundation course - perfect for getting started'
                    learning_path.append(course)

        return learning_path

    @staticmethod
    def _get_path_reason(position, difficulty, total_courses):
        """Generate explanation for course position in learning path"""
        if position == 0:
            return f'🎯 Start here - {difficulty} level introduction'
        elif position == total_courses - 1:
            return f'🏆 Final milestone - master {difficulty} concepts'
        elif difficulty == 'beginner':
            return '📖 Building foundations'
        elif difficulty == 'intermediate':
            return '📈 Expanding your skills'
        elif difficulty == 'advanced':
            return '🚀 Advanced mastery'
        else:
            return f'Step {position + 1} in your journey'

    @staticmethod
    def get_personalized_dashboard(user_id):
        """Get comprehensive personalized recommendations for dashboard"""
        result = {
            'mood_based': [],
            'history_based': [],
            'collaborative': [],
            'popular': [],
            'continue_learning': []
        }

        # Mood-based recommendations with explanations
        mood_recs = Recommender.get_mood_based_recommendations(user_id, limit=4)
        result['mood_based'] = mood_recs['courses']
        result['current_mood'] = mood_recs['mood']
        for course in result['mood_based']:
            course['explanation'] = Recommender.get_explanation_for_recommendation(
                user_id, course['course_id'], 'mood_based'
            )

        # History-based recommendations (Content-based) with explanations
        result['history_based'] = Recommender.get_history_based_recommendations(user_id, limit=4)
        for course in result['history_based']:
            course['explanation'] = Recommender.get_explanation_for_recommendation(
                user_id, course['course_id'], 'history_based'
            )

        # Collaborative filtering recommendations with explanations
        result['collaborative'] = Recommender.get_collaborative_filtering_recommendations(user_id, limit=4)
        for course in result['collaborative']:
            course['explanation'] = Recommender.get_explanation_for_recommendation(
                user_id, course['course_id'], 'collaborative'
            )

        # Popular courses with explanations
        result['popular'] = Recommender.get_popular_courses(user_id, limit=4)
        for course in result['popular']:
            course['explanation'] = Recommender.get_explanation_for_recommendation(
                user_id, course['course_id'], 'popularity'
            )

        # Continue learning (in-progress courses)
        result['continue_learning'] = Course.get_user_enrollments(user_id, status='active')

        return result

    @staticmethod
    def _save_recommendations(user_id, course_ids, recommendation_type):
        """Save recommendations to database for tracking"""
        if not course_ids:
            return

        records = [(user_id, cid, recommendation_type, 0.9) for cid in course_ids]

        query = """
            INSERT INTO recommendations (user_id, course_id, recommendation_type, relevance_score)
            VALUES (%s, %s, %s, %s)
        """

        try:
            db.execute_many(query, records)
        except Exception as e:
            # Silently fail if recommendation already exists
            pass

    @staticmethod
    def track_recommendation_click(user_id, course_id):
        """Track when a user clicks on a recommendation"""
        query = """
            UPDATE recommendations 
            SET clicked = TRUE 
            WHERE user_id = %s AND course_id = %s
            ORDER BY generated_at DESC
            LIMIT 1
        """
        db.execute_query(query, (user_id, course_id))

    @staticmethod
    def get_recommendation_stats(user_id):
        """Get statistics about recommendations for the user"""
        query = """
            SELECT 
                recommendation_type,
                COUNT(*) as total_recommendations,
                SUM(clicked) as total_clicks,
                (SUM(clicked) / COUNT(*) * 100) as click_rate
            FROM recommendations
            WHERE user_id = %s
            GROUP BY recommendation_type
        """
        return db.execute_query(query, (user_id,), fetch=True)

    @staticmethod
    def get_time_based_recommendations(user_id, available_minutes, limit=6):
        """Get course recommendations with lessons that fit available time"""
        # Recommend courses that have lessons/modules fitting the available time
        # Strategy: Find courses with lessons around the available duration

        if available_minutes <= 30:
            # Short sessions - recommend courses with short lessons
            query = """
                SELECT DISTINCT
                    c.*,
                    cat.category_name,
                    cat.icon as category_icon,
                    cs.total_modules,
                    cs.total_lessons,
                    AVG(l.duration) as avg_lesson_duration
                FROM courses c
                JOIN categories cat ON c.category_id = cat.category_id
                LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
                JOIN modules m ON c.course_id = m.course_id
                JOIN lessons l ON m.module_id = l.module_id
                LEFT JOIN enrollments e ON c.course_id = e.course_id AND e.user_id = %s
                WHERE c.is_active = TRUE
                AND e.enrollment_id IS NULL
                GROUP BY c.course_id
                HAVING avg_lesson_duration <= %s
                ORDER BY RAND(), c.rating DESC
                LIMIT %s
            """
            courses = db.execute_query(query, (user_id, available_minutes, limit), fetch=True)
        else:
            # Longer sessions - recommend any course with enrolled progress or new courses
            query = """
                SELECT 
                    c.*,
                    cat.category_name,
                    cat.icon as category_icon,
                    cs.total_modules,
                    cs.total_lessons,
                    COALESCE(e.progress_percentage, 0) as progress
                FROM courses c
                JOIN categories cat ON c.category_id = cat.category_id
                LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
                LEFT JOIN enrollments e ON c.course_id = e.course_id AND e.user_id = %s
                WHERE c.is_active = TRUE
                AND (e.enrollment_id IS NULL OR (e.enrollment_id IS NOT NULL AND e.progress_percentage < 100))
                ORDER BY 
                    CASE WHEN e.enrollment_id IS NOT NULL THEN 0 ELSE 1 END,
                    RAND(), 
                    c.rating DESC
                LIMIT %s
            """
            courses = db.execute_query(query, (user_id, limit), fetch=True)

        # If no courses found, return popular courses regardless of lesson duration
        if not courses:
            query = """
                SELECT 
                    c.*,
                    cat.category_name,
                    cat.icon as category_icon,
                    cs.total_modules,
                    cs.total_lessons
                FROM courses c
                JOIN categories cat ON c.category_id = cat.category_id
                LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
                LEFT JOIN enrollments e ON c.course_id = e.course_id AND e.user_id = %s
                WHERE c.is_active = TRUE
                AND e.enrollment_id IS NULL
                ORDER BY RAND(), c.rating DESC
                LIMIT %s
            """
            courses = db.execute_query(query, (user_id, limit), fetch=True)

        # Add time-fit explanation to each course
        for course in courses:
            if available_minutes <= 30:
                course['time_explanation'] = f"Perfect for {available_minutes} min - bite-sized lessons"
            elif available_minutes <= 60:
                course['time_explanation'] = f"Great for {available_minutes} min - complete a module"
            else:
                course['time_explanation'] = f"Ideal for {available_minutes // 60}h session - dive deep"

        # Save recommendations
        if courses:
            Recommender._save_recommendations(user_id, [c['course_id'] for c in courses], 'time_based')

        return courses

    @staticmethod
    def get_ml_personalized_recommendations(user_id, limit=10):
        """ML-based recommendations using user-course similarity matrix"""
        # Get all users and their enrollments with ratings (progress as implicit rating)
        query_user_courses = """
            SELECT 
                e.user_id,
                e.course_id,
                (e.progress_percentage / 100.0) * 5 as implicit_rating,
                DATEDIFF(NOW(), e.enrolled_at) as days_since_access
            FROM enrollments e
            WHERE e.progress_percentage > 0
        """
        user_courses = db.execute_query(query_user_courses, fetch=True)

        if not user_courses or len(user_courses) < 5:
            # Not enough data for ML, fallback to history-based
            return Recommender.get_history_based_recommendations(user_id, limit)

        # Build user-course matrix
        users = sorted(set([uc['user_id'] for uc in user_courses]))
        courses = sorted(set([uc['course_id'] for uc in user_courses]))

        if user_id not in users:
            # New user, fallback
            return Recommender.get_popular_courses(user_id, limit)

        user_index = {u: idx for idx, u in enumerate(users)}
        course_index = {c: idx for idx, c in enumerate(courses)}

        # Create user-course matrix with recency weighting
        matrix = np.zeros((len(users), len(courses)))
        for uc in user_courses:
            u_idx = user_index[uc['user_id']]
            c_idx = course_index[uc['course_id']]
            # Apply time decay: older interactions get lower weight
            recency_weight = 1.0 / (1.0 + float(uc['days_since_access']) / 30.0)
            matrix[u_idx, c_idx] = float(uc['implicit_rating']) * recency_weight

        # Calculate user similarity using cosine similarity
        current_user_idx = user_index[user_id]
        user_similarity = cosine_similarity([matrix[current_user_idx]], matrix)[0]

        # Get top similar users (excluding self)
        similar_user_indices = np.argsort(user_similarity)[::-1][1:21]  # Top 20 similar users

        # Predict ratings for courses user hasn't taken
        enrolled_courses = set([uc['course_id'] for uc in user_courses if uc['user_id'] == user_id])
        predictions = {}

        for course_id in courses:
            if course_id not in enrolled_courses:
                c_idx = course_index[course_id]
                # Weighted average of similar users' ratings
                weighted_sum = 0
                similarity_sum = 0

                for similar_idx in similar_user_indices:
                    if matrix[similar_idx, c_idx] > 0:
                        weighted_sum += user_similarity[similar_idx] * matrix[similar_idx, c_idx]
                        similarity_sum += user_similarity[similar_idx]

                if similarity_sum > 0:
                    predicted_rating = weighted_sum / similarity_sum
                    predictions[course_id] = predicted_rating

        # Get top predicted courses
        top_course_ids = sorted(predictions.keys(), key=lambda x: predictions[x], reverse=True)[:limit]

        if not top_course_ids:
            # Fallback if no predictions
            return Recommender.get_popular_courses(user_id, limit)

        # Fetch course details
        placeholders = ','.join(['%s'] * len(top_course_ids))
        query = f"""
            SELECT 
                c.*,
                cat.category_name,
                cat.icon as category_icon,
                cs.total_modules,
                cs.total_lessons
            FROM courses c
            JOIN categories cat ON c.category_id = cat.category_id
            LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
            WHERE c.course_id IN ({placeholders})
            AND c.is_active = TRUE
        """

        courses_result = db.execute_query(query, tuple(top_course_ids), fetch=True)

        # Add ML prediction score to each course
        for course in courses_result:
            course['ml_score'] = predictions.get(course['course_id'], 0)
            course[
                'recommendation_reason'] = f'ML predicted match score: {predictions.get(course["course_id"], 0):.2f}/5.0'

        # Sort by ML score
        courses_result.sort(key=lambda x: x['ml_score'], reverse=True)

        # Save recommendations
        if courses_result:
            Recommender._save_recommendations(user_id, [c['course_id'] for c in courses_result], 'ml_based')

        return courses_result

    @staticmethod
    def get_content_similarity_recommendations(user_id, limit=6):
        """ML-based content similarity using course features"""
        # Get user's enrolled courses
        query_user_courses = """
            SELECT DISTINCT c.course_id, c.category_id, c.difficulty_level,
                   GROUP_CONCAT(DISTINCT ct.tag_name SEPARATOR ',') as tags
            FROM enrollments e
            JOIN courses c ON e.course_id = c.course_id
            LEFT JOIN course_tags ct ON c.course_id = ct.course_id
            WHERE e.user_id = %s
            GROUP BY c.course_id, c.category_id, c.difficulty_level
        """
        user_courses = db.execute_query(query_user_courses, (user_id,), fetch=True)

        if not user_courses:
            return Recommender.get_popular_courses(user_id, limit)

        # Get all available courses
        query_all_courses = """
            SELECT c.course_id, c.category_id, c.difficulty_level,
                   GROUP_CONCAT(DISTINCT ct.tag_name SEPARATOR ',') as tags
            FROM courses c
            LEFT JOIN course_tags ct ON c.course_id = ct.course_id
            LEFT JOIN enrollments e ON c.course_id = e.course_id AND e.user_id = %s
            WHERE c.is_active = TRUE
            AND e.enrollment_id IS NULL
            GROUP BY c.course_id, c.category_id, c.difficulty_level
        """
        all_courses = db.execute_query(query_all_courses, (user_id,), fetch=True)

        if not all_courses:
            return []

        # Extract all unique tags and categories
        all_tags = set()
        all_categories = set()
        all_difficulties = {'Beginner': 0, 'Intermediate': 1, 'Advanced': 2}

        for course in user_courses + all_courses:
            if course['tags']:
                all_tags.update(course['tags'].split(','))
            if course['category_id']:
                all_categories.add(course['category_id'])

        all_tags = sorted(all_tags)
        all_categories = sorted(all_categories)

        # Create feature vectors for user's courses
        def create_feature_vector(course):
            vector = []
            # Category one-hot encoding
            vector.extend([1 if cat == course['category_id'] else 0 for cat in all_categories])
            # Difficulty encoding
            diff_val = all_difficulties.get(course['difficulty_level'], 0)
            vector.append(diff_val / 2.0)  # Normalize to 0-1
            # Tag presence
            course_tags = set(course['tags'].split(',')) if course['tags'] else set()
            vector.extend([1 if tag in course_tags else 0 for tag in all_tags])
            return np.array(vector)

        # Create user profile (average of enrolled courses)
        user_vectors = [create_feature_vector(c) for c in user_courses]
        user_profile = np.mean(user_vectors, axis=0)

        # Calculate similarity with all available courses
        similarities = {}
        for course in all_courses:
            course_vector = create_feature_vector(course)
            similarity = cosine_similarity([user_profile], [course_vector])[0][0]
            similarities[course['course_id']] = similarity

        # Get top similar courses
        top_course_ids = sorted(similarities.keys(), key=lambda x: similarities[x], reverse=True)[:limit]

        # Fetch full course details
        placeholders = ','.join(['%s'] * len(top_course_ids))
        query = f"""
            SELECT 
                c.*,
                cat.category_name,
                cat.icon as category_icon,
                cs.total_modules,
                cs.total_lessons
            FROM courses c
            JOIN categories cat ON c.category_id = cat.category_id
            LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
            WHERE c.course_id IN ({placeholders})
        """

        courses_result = db.execute_query(query, tuple(top_course_ids), fetch=True)

        # Add similarity scores
        for course in courses_result:
            course['similarity_score'] = similarities.get(course['course_id'], 0)
            course[
                'recommendation_reason'] = f'Content similarity: {similarities.get(course["course_id"], 0) * 100:.0f}% match'

        courses_result.sort(key=lambda x: x['similarity_score'], reverse=True)

        return courses_result

    @staticmethod
    def get_category_recommendations(user_id, category_id, limit=6):
        """Get recommended courses from a specific category with diversity"""
        # Get courses from this category that user hasn't enrolled in
        query = """
            SELECT 
                c.*,
                cat.category_name,
                cat.icon as category_icon,
                cs.total_modules,
                cs.total_lessons
            FROM courses c
            JOIN categories cat ON c.category_id = cat.category_id
            LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
            LEFT JOIN enrollments e ON c.course_id = e.course_id AND e.user_id = %s
            WHERE c.category_id = %s
            AND c.is_active = TRUE
            AND e.enrollment_id IS NULL
            ORDER BY RAND(), c.rating DESC, c.total_enrollments DESC
            LIMIT %s
        """

        return db.execute_query(query, (user_id, category_id, limit), fetch=True)