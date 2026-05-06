from database.db_connection import db


class Course:
    """Course model for managing course data"""

    @staticmethod
    def get_all_courses(category_id=None, difficulty=None, search_term=None):
        """Get all courses with optional filters"""
        query = """
            SELECT 
                c.*,
                cat.category_name,
                cat.icon as category_icon,
                cs.total_modules,
                cs.total_lessons,
                cs.total_quizzes,
                cs.total_duration_minutes
            FROM courses c
            LEFT JOIN categories cat ON c.category_id = cat.category_id
            LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
            WHERE c.is_active = TRUE
        """
        params = []

        if category_id:
            query += " AND c.category_id = %s"
            params.append(category_id)

        if difficulty:
            query += " AND c.difficulty_level = %s"
            params.append(difficulty)

        if search_term:
            query += " AND (c.title LIKE %s OR c.description LIKE %s)"
            search_pattern = f"%{search_term}%"
            params.extend([search_pattern, search_pattern])

        query += " ORDER BY c.rating DESC, c.total_enrollments DESC"

        return db.execute_query(query, tuple(params) if params else None, fetch=True)

    @staticmethod
    def get_course_by_id(course_id):
        """Get detailed course information"""
        query = """
            SELECT 
                c.*,
                cat.category_name,
                cat.icon as category_icon,
                cs.total_modules,
                cs.total_lessons,
                cs.total_quizzes,
                cs.total_duration_minutes
            FROM courses c
            LEFT JOIN categories cat ON c.category_id = cat.category_id
            LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
            WHERE c.course_id = %s
        """
        return db.execute_query(query, (course_id,), fetch=True, fetchone=True)

    @staticmethod
    def get_course_modules(course_id):
        """Get all modules for a course"""
        query = """
            SELECT * FROM modules 
            WHERE course_id = %s 
            ORDER BY module_number
        """
        return db.execute_query(query, (course_id,), fetch=True)

    @staticmethod
    def get_module_lessons(module_id):
        """Get all lessons for a module"""
        query = """
            SELECT * FROM lessons 
            WHERE module_id = %s 
            ORDER BY lesson_number
        """
        return db.execute_query(query, (module_id,), fetch=True)

    @staticmethod
    def get_course_tags(course_id):
        """Get all tags for a course"""
        query = "SELECT tag_name FROM course_tags WHERE course_id = %s"
        tags = db.execute_query(query, (course_id,), fetch=True)
        return [tag['tag_name'] for tag in tags] if tags else []

    @staticmethod
    def get_categories():
        """Get all course categories"""
        query = "SELECT * FROM categories ORDER BY category_name"
        return db.execute_query(query, fetch=True)

    @staticmethod
    def enroll_user(user_id, course_id):
        """Enroll a user in a course"""
        query = """
            INSERT INTO enrollments (user_id, course_id)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE enrolled_at = NOW(), status = 'active'
        """
        result = db.execute_query(query, (user_id, course_id))

        # Also record viewing history for better recommendations
        Course.record_viewing(user_id, course_id)

        return result

    @staticmethod
    def get_user_enrollments(user_id, status=None):
        """Get all courses a user is enrolled in"""
        query = """
            SELECT 
                e.*,
                c.title,
                c.description,
                c.thumbnail_url,
                c.difficulty_level,
                c.estimated_duration,
                cat.category_name
            FROM enrollments e
            JOIN courses c ON e.course_id = c.course_id
            JOIN categories cat ON c.category_id = cat.category_id
            WHERE e.user_id = %s
        """
        params = [user_id]

        if status:
            query += " AND e.status = %s"
            params.append(status)

        query += " ORDER BY e.enrolled_at DESC"

        return db.execute_query(query, tuple(params), fetch=True)

    @staticmethod
    def is_user_enrolled(user_id, course_id):
        """Check if user is enrolled in a course"""
        query = """
            SELECT enrollment_id FROM enrollments 
            WHERE user_id = %s AND course_id = %s
        """
        result = db.execute_query(query, (user_id, course_id), fetch=True, fetchone=True)
        return result is not None

    @staticmethod
    def get_course_progress(user_id, course_id):
        """Get user's progress in a specific course"""
        query = """
            SELECT 
                e.progress_percentage,
                e.enrolled_at,
                e.status,
                COUNT(DISTINCT lp.lesson_id) as lessons_completed,
                COUNT(DISTINCT l.lesson_id) as total_lessons,
                SUM(lp.time_spent) as total_time_spent
            FROM enrollments e
            LEFT JOIN modules m ON e.course_id = m.course_id
            LEFT JOIN lessons l ON m.module_id = l.module_id
            LEFT JOIN lesson_progress lp ON l.lesson_id = lp.lesson_id AND lp.user_id = e.user_id AND lp.completed = TRUE
            WHERE e.user_id = %s AND e.course_id = %s
            GROUP BY e.enrollment_id
        """
        return db.execute_query(query, (user_id, course_id), fetch=True, fetchone=True)

    @staticmethod
    def get_course_reviews(course_id, limit=10):
        """Get reviews for a course"""
        query = """
            SELECT 
                cr.*,
                u.first_name,
                u.last_name
            FROM course_reviews cr
            JOIN users u ON cr.user_id = u.user_id
            WHERE cr.course_id = %s
            ORDER BY cr.created_at DESC
            LIMIT %s
        """
        return db.execute_query(query, (course_id, limit), fetch=True)

    @staticmethod
    def add_review(user_id, course_id, rating, review_text):
        """Add or update a course review"""
        query = """
            INSERT INTO course_reviews (user_id, course_id, rating, review_text)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE rating = VALUES(rating), review_text = VALUES(review_text), updated_at = NOW()
        """
        return db.execute_query(query, (user_id, course_id, rating, review_text))

    @staticmethod
    def record_viewing(user_id, course_id, time_spent=0):
        """Record course viewing in history"""
        query = """
            INSERT INTO viewing_history (user_id, course_id, time_spent)
            VALUES (%s, %s, %s)
        """
        return db.execute_query(query, (user_id, course_id, time_spent))

    @staticmethod
    def semantic_search(search_term, category_id=None, difficulty=None, limit=20):
        """
        Smart semantic search with concept mapping
        Maps search terms to relevant courses using Python logic
        """
        search_lower = search_term.lower()
        word_pattern = f"%{search_term}%"

        # Simple base query
        query = """
            SELECT DISTINCT
                c.*,
                cat.category_name,
                cat.icon as category_icon,
                cs.total_modules,
                cs.total_lessons,
                cs.total_quizzes,
                cs.total_duration_minutes
            FROM courses c
            LEFT JOIN categories cat ON c.category_id = cat.category_id
            LEFT JOIN course_statistics cs ON c.course_id = cs.course_id
            WHERE c.is_active = TRUE
            AND (
                LOWER(c.title) LIKE %s
                OR LOWER(c.description) LIKE %s
                OR LOWER(cat.category_name) LIKE %s
                OR EXISTS (
                    SELECT 1 FROM course_tags ct 
                    WHERE ct.course_id = c.course_id 
                    AND LOWER(ct.tag_name) LIKE %s
                )
            )
        """

        params = [word_pattern, word_pattern, word_pattern, word_pattern]

        # Add semantic mappings to WHERE clause
        if 'oop' in search_lower or 'oops' in search_lower or 'object' in search_lower:
            query += " OR (LOWER(c.title) LIKE '%java%' OR LOWER(c.title) LIKE '%python%' OR LOWER(c.title) LIKE '%c++%')"

        if 'design' in search_lower or 'ui' in search_lower or 'ux' in search_lower:
            query += " OR LOWER(cat.category_name) LIKE '%design%'"

        if 'software' in search_lower or 'programming' in search_lower or 'coding' in search_lower:
            query += " OR LOWER(cat.category_name) LIKE '%development%'"

        if 'business' in search_lower or 'management' in search_lower or 'entrepreneur' in search_lower:
            query += " OR (LOWER(cat.category_name) LIKE '%business%' OR LOWER(cat.category_name) LIKE '%marketing%')"

        if 'personality' in search_lower or 'soft skill' in search_lower or 'communication' in search_lower or 'leadership' in search_lower:
            query += " OR (LOWER(c.title) LIKE '%communication%' OR LOWER(c.title) LIKE '%leadership%' OR LOWER(c.title) LIKE '%skill%')"

        if 'dsa' in search_lower or 'algorithm' in search_lower or 'data structure' in search_lower:
            query += " OR (LOWER(c.title) LIKE '%java%' OR LOWER(c.title) LIKE '%python%')"

        if 'frontend' in search_lower or 'front-end' in search_lower:
            query += " OR (LOWER(c.title) LIKE '%web%' OR LOWER(c.title) LIKE '%javascript%' OR LOWER(c.title) LIKE '%react%')"

        if 'backend' in search_lower or 'back-end' in search_lower:
            query += " OR (LOWER(c.title) LIKE '%server%' OR LOWER(c.title) LIKE '%api%' OR LOWER(c.title) LIKE '%node%')"

        if 'machine learning' in search_lower or 'ml' in search_lower or 'ai' in search_lower:
            query += " OR (LOWER(c.title) LIKE '%machine%' OR LOWER(c.title) LIKE '%data%')"

        # Add optional filters
        if category_id:
            query += " AND c.category_id = %s"
            params.append(category_id)

        if difficulty:
            query += " AND c.difficulty_level = %s"
            params.append(difficulty)

        # Order by relevance
        query += " ORDER BY c.rating DESC, c.total_enrollments DESC LIMIT %s"
        params.append(limit)

        results = db.execute_query(query, tuple(params), fetch=True)

        # Calculate relevance scores in Python
        if results:
            for course in results:
                score = 0
                title_lower = course['title'].lower()
                desc_lower = course['description'].lower() if course['description'] else ''
                cat_lower = course['category_name'].lower() if course['category_name'] else ''

                # Exact title match
                if search_lower == title_lower:
                    score += 100
                elif search_lower in title_lower:
                    score += 50

                # Description match
                if search_lower in desc_lower:
                    score += 30

                # Category match
                if search_lower in cat_lower:
                    score += 80

                # Semantic matches
                if 'oop' in search_lower and any(x in title_lower for x in ['java', 'python', 'c++']):
                    score += 85
                if 'design' in search_lower and 'design' in cat_lower:
                    score += 70
                if 'software' in search_lower and 'development' in cat_lower:
                    score += 85
                if 'business' in search_lower and ('business' in cat_lower or 'marketing' in cat_lower):
                    score += 85

                course['relevance_score'] = score

            # Sort by relevance score
            results.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)

        return results