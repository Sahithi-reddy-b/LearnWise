from database.db_connection import db

class Progress:
    """Progress tracking model for lessons and modules"""
    
    @staticmethod
    def mark_lesson_complete(user_id, lesson_id, time_spent=0):
        """Mark a lesson as complete"""
        query = """
            INSERT INTO lesson_progress (user_id, lesson_id, completed, time_spent, completed_at)
            VALUES (%s, %s, TRUE, %s, NOW())
            ON DUPLICATE KEY UPDATE 
                completed = TRUE, 
                time_spent = time_spent + VALUES(time_spent),
                completed_at = IF(completed = FALSE, NOW(), completed_at),
                last_accessed = NOW()
        """
        return db.execute_query(query, (user_id, lesson_id, time_spent))
    
    @staticmethod
    def update_lesson_progress(user_id, lesson_id, time_spent=0):
        """Update lesson progress without marking complete"""
        query = """
            INSERT INTO lesson_progress (user_id, lesson_id, completed, time_spent, last_accessed)
            VALUES (%s, %s, FALSE, %s, NOW())
            ON DUPLICATE KEY UPDATE 
                time_spent = time_spent + VALUES(time_spent),
                last_accessed = NOW()
        """
        return db.execute_query(query, (user_id, lesson_id, time_spent))
    
    @staticmethod
    def get_lesson_progress(user_id, lesson_id):
        """Get progress for a specific lesson"""
        query = """
            SELECT * FROM lesson_progress 
            WHERE user_id = %s AND lesson_id = %s
        """
        return db.execute_query(query, (user_id, lesson_id), fetch=True, fetchone=True)
    
    @staticmethod
    def get_module_progress(user_id, module_id):
        """Get progress summary for a module"""
        query = """
            SELECT 
                COUNT(l.lesson_id) as total_lessons,
                COUNT(CASE WHEN lp.completed = TRUE THEN 1 END) as completed_lessons,
                SUM(COALESCE(lp.time_spent, 0)) as total_time_spent,
                (COUNT(CASE WHEN lp.completed = TRUE THEN 1 END) / COUNT(l.lesson_id) * 100) as completion_percentage
            FROM lessons l
            LEFT JOIN lesson_progress lp ON l.lesson_id = lp.lesson_id AND lp.user_id = %s
            WHERE l.module_id = %s
        """
        return db.execute_query(query, (user_id, module_id), fetch=True, fetchone=True)
    
    @staticmethod
    def get_course_progress_detailed(user_id, course_id):
        """Get detailed progress for all modules in a course"""
        query = """
            SELECT 
                m.module_id,
                m.module_number,
                m.title as module_title,
                m.estimated_duration,
                COUNT(l.lesson_id) as total_lessons,
                COUNT(CASE WHEN lp.completed = TRUE THEN 1 END) as completed_lessons,
                SUM(COALESCE(lp.time_spent, 0)) as time_spent,
                (COUNT(CASE WHEN lp.completed = TRUE THEN 1 END) / COUNT(l.lesson_id) * 100) as completion_percentage
            FROM modules m
            LEFT JOIN lessons l ON m.module_id = l.module_id
            LEFT JOIN lesson_progress lp ON l.lesson_id = lp.lesson_id AND lp.user_id = %s
            WHERE m.course_id = %s
            GROUP BY m.module_id
            ORDER BY m.module_number
        """
        return db.execute_query(query, (user_id, course_id), fetch=True)
    
    @staticmethod
    def get_user_daily_stats(user_id, days=7):
        """Get user's daily learning statistics"""
        query = """
            SELECT * FROM daily_stats 
            WHERE user_id = %s 
            ORDER BY stat_date DESC 
            LIMIT %s
        """
        return db.execute_query(query, (user_id, days), fetch=True)
    
    @staticmethod
    def update_daily_stats(user_id, lessons_completed=0, quizzes_taken=0, time_spent=0):
        """Update today's statistics"""
        query = """
            INSERT INTO daily_stats (user_id, stat_date, total_time_spent, lessons_completed, quizzes_taken)
            VALUES (%s, CURDATE(), %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                total_time_spent = total_time_spent + VALUES(total_time_spent),
                lessons_completed = lessons_completed + VALUES(lessons_completed),
                quizzes_taken = quizzes_taken + VALUES(quizzes_taken)
        """
        return db.execute_query(query, (user_id, time_spent, lessons_completed, quizzes_taken))
    
    @staticmethod
    def get_achievements(user_id):
        """Get user's earned achievements"""
        query = """
            SELECT 
                a.achievement_id,
                a.achievement_name,
                a.description,
                a.badge_icon,
                a.points,
                ua.earned_at
            FROM user_achievements ua
            JOIN achievements a ON ua.achievement_id = a.achievement_id
            WHERE ua.user_id = %s
            ORDER BY ua.earned_at DESC
        """
        return db.execute_query(query, (user_id,), fetch=True)
    
    @staticmethod
    def get_available_achievements():
        """Get all available achievements"""
        query = "SELECT * FROM achievements ORDER BY points"
        return db.execute_query(query, fetch=True)
    
    @staticmethod
    def award_achievement(user_id, achievement_id):
        """Award an achievement to a user"""
        query = """
            INSERT IGNORE INTO user_achievements (user_id, achievement_id)
            VALUES (%s, %s)
        """
        return db.execute_query(query, (user_id, achievement_id))
    
    @staticmethod
    def get_certificates(user_id):
        """Get user's certificates"""
        query = """
            SELECT 
                cert.certificate_id,
                cert.certificate_code,
                cert.issued_at,
                c.title as course_title,
                c.instructor_name
            FROM certificates cert
            JOIN courses c ON cert.course_id = c.course_id
            WHERE cert.user_id = %s
            ORDER BY cert.issued_at DESC
        """
        return db.execute_query(query, (user_id,), fetch=True)
    
    @staticmethod
    def issue_certificate(user_id, course_id):
        """Issue a certificate for course completion"""
        import random
        import string
        
        # Generate unique certificate code
        certificate_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
        
        query = """
            INSERT INTO certificates (user_id, course_id, certificate_code)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE certificate_code = certificate_code
        """
        return db.execute_query(query, (user_id, course_id, certificate_code))
