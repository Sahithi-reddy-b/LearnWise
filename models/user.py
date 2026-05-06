from database.db_connection import db


class User:
    """User model for authentication and profile management"""

    @staticmethod
    def create_user(email, password, first_name, last_name, date_of_birth=None, bio=None):
        """Create a new user"""
        query = """
            INSERT INTO users (email, password_hash, first_name, last_name, date_of_birth, bio)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        return db.execute_query(query, (email, password, first_name, last_name, date_of_birth, bio))

    @staticmethod
    def authenticate(email, password):
        """Authenticate user with email and password"""
        query = "SELECT * FROM users WHERE email = %s AND is_active = TRUE"
        user = db.execute_query(query, (email,), fetch=True, fetchone=True)

        if user and user['password_hash'] == password:
            # Update last login
            db.execute_query("UPDATE users SET last_login = NOW() WHERE user_id = %s", (user['user_id'],))
            return user
        return None

    @staticmethod
    def get_user_by_id(user_id):
        """Get user by ID"""
        query = "SELECT * FROM users WHERE user_id = %s"
        return db.execute_query(query, (user_id,), fetch=True, fetchone=True)

    @staticmethod
    def get_user_by_email(email):
        """Get user by email"""
        query = "SELECT * FROM users WHERE email = %s"
        return db.execute_query(query, (email,), fetch=True, fetchone=True)

    @staticmethod
    def update_profile(user_id, first_name=None, last_name=None, bio=None, profile_picture=None):
        """Update user profile"""
        updates = []
        params = []

        if first_name:
            updates.append("first_name = %s")
            params.append(first_name)
        if last_name:
            updates.append("last_name = %s")
            params.append(last_name)
        if bio is not None:
            updates.append("bio = %s")
            params.append(bio)
        if profile_picture:
            updates.append("profile_picture = %s")
            params.append(profile_picture)

        if updates:
            params.append(user_id)
            query = f"UPDATE users SET {', '.join(updates)} WHERE user_id = %s"
            db.execute_query(query, tuple(params))
            return True
        return False

    @staticmethod
    def get_user_stats(user_id):
        """Get comprehensive user statistics"""
        query = """
            SELECT * FROM user_progress_summary WHERE user_id = %s
        """
        return db.execute_query(query, (user_id,), fetch=True, fetchone=True)

    @staticmethod
    def get_recent_activity(user_id, limit=10):
        """Get user's recent learning activity"""
        query = """
            SELECT 
                lp.last_accessed,
                l.title as lesson_title,
                m.title as module_title,
                c.title as course_title,
                lp.completed,
                lp.time_spent
            FROM lesson_progress lp
            JOIN lessons l ON lp.lesson_id = l.lesson_id
            JOIN modules m ON l.module_id = m.module_id
            JOIN courses c ON m.course_id = c.course_id
            WHERE lp.user_id = %s
            ORDER BY lp.last_accessed DESC
            LIMIT %s
        """
        return db.execute_query(query, (user_id, limit), fetch=True)

    @staticmethod
    def record_mood(user_id, mood_state):
        """Record user's current mood"""
        query = "INSERT INTO user_moods (user_id, mood_state) VALUES (%s, %s)"
        return db.execute_query(query, (user_id, mood_state))

    @staticmethod
    def get_latest_mood(user_id):
        """Get user's most recent mood"""
        query = """
            SELECT mood_state, recorded_at 
            FROM user_moods 
            WHERE user_id = %s 
            ORDER BY recorded_at DESC 
            LIMIT 1
        """
        return db.execute_query(query, (user_id,), fetch=True, fetchone=True)