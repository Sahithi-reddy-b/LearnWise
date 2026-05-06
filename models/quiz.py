from database.db_connection import db

class Quiz:
    """Quiz model for managing quizzes and assessments"""
    
    @staticmethod
    def get_quiz_by_id(quiz_id):
        """Get quiz details"""
        query = """
            SELECT 
                q.*,
                m.title as module_title,
                c.title as course_title
            FROM quizzes q
            JOIN modules m ON q.module_id = m.module_id
            JOIN courses c ON m.course_id = c.course_id
            WHERE q.quiz_id = %s
        """
        return db.execute_query(query, (quiz_id,), fetch=True, fetchone=True)
    
    @staticmethod
    def get_module_quizzes(module_id):
        """Get all quizzes for a module"""
        query = "SELECT * FROM quizzes WHERE module_id = %s"
        return db.execute_query(query, (module_id,), fetch=True)
    
    @staticmethod
    def get_quiz_questions(quiz_id):
        """Get all questions for a quiz with options"""
        query = """
            SELECT 
                q.question_id,
                q.question_text,
                q.question_type,
                q.points,
                qo.option_id,
                qo.option_text,
                qo.is_correct,
                qo.option_order
            FROM questions q
            LEFT JOIN question_options qo ON q.question_id = qo.question_id
            WHERE q.quiz_id = %s
            ORDER BY q.question_id, qo.option_order
        """
        results = db.execute_query(query, (quiz_id,), fetch=True)
        
        # Organize into structured format
        questions = {}
        for row in results:
            qid = row['question_id']
            if qid not in questions:
                questions[qid] = {
                    'question_id': qid,
                    'question_text': row['question_text'],
                    'question_type': row['question_type'],
                    'points': row['points'],
                    'options': []
                }
            
            if row['option_id']:
                questions[qid]['options'].append({
                    'option_id': row['option_id'],
                    'option_text': row['option_text'],
                    'is_correct': row['is_correct'],
                    'option_order': row['option_order']
                })
        
        return list(questions.values())
    
    @staticmethod
    def start_quiz_attempt(user_id, quiz_id):
        """Start a new quiz attempt (returns attempt_id)"""
        # This creates a placeholder; actual score will be updated on submission
        query = """
            INSERT INTO quiz_attempts (user_id, quiz_id, score, passed)
            VALUES (%s, %s, 0, FALSE)
        """
        return db.execute_query(query, (user_id, quiz_id))
    
    @staticmethod
    def submit_quiz(user_id, quiz_id, answers, time_taken=None):
        """Submit quiz answers and calculate score"""
        # Get all questions with correct answers
        questions = Quiz.get_quiz_questions(quiz_id)
        
        total_points = sum(q['points'] for q in questions)
        earned_points = 0
        
        # Create attempt
        attempt_id = db.execute_query(
            "INSERT INTO quiz_attempts (user_id, quiz_id, score, time_taken) VALUES (%s, %s, 0, %s)",
            (user_id, quiz_id, time_taken)
        )
        
        # Process each answer
        answer_records = []
        for question in questions:
            qid = question['question_id']
            selected_option = answers.get(qid)
            
            if selected_option:
                # Find if answer is correct
                correct_option = next((opt for opt in question['options'] if opt['is_correct']), None)
                is_correct = correct_option and correct_option['option_id'] == selected_option
                
                if is_correct:
                    earned_points += question['points']
                
                answer_records.append((attempt_id, qid, selected_option, is_correct))
        
        # Save all answers
        if answer_records:
            db.execute_many(
                "INSERT INTO quiz_answers (attempt_id, question_id, selected_option_id, is_correct) VALUES (%s, %s, %s, %s)",
                answer_records
            )
        
        # Calculate score percentage
        score = (earned_points / total_points * 100) if total_points > 0 else 0
        
        # Get passing score
        quiz = Quiz.get_quiz_by_id(quiz_id)
        passed = score >= quiz['passing_score']
        
        # Update attempt with final score
        db.execute_query(
            "UPDATE quiz_attempts SET score = %s, passed = %s WHERE attempt_id = %s",
            (score, passed, attempt_id)
        )
        
        return {
            'attempt_id': attempt_id,
            'score': score,
            'passed': passed,
            'earned_points': earned_points,
            'total_points': total_points
        }
    
    @staticmethod
    def get_user_attempts(user_id, quiz_id=None):
        """Get user's quiz attempts"""
        query = """
            SELECT 
                qa.*,
                q.title as quiz_title,
                q.passing_score,
                m.title as module_title,
                c.title as course_title
            FROM quiz_attempts qa
            JOIN quizzes q ON qa.quiz_id = q.quiz_id
            JOIN modules m ON q.module_id = m.module_id
            JOIN courses c ON m.course_id = c.course_id
            WHERE qa.user_id = %s
        """
        params = [user_id]
        
        if quiz_id:
            query += " AND qa.quiz_id = %s"
            params.append(quiz_id)
        
        query += " ORDER BY qa.attempted_at DESC"
        
        return db.execute_query(query, tuple(params), fetch=True)
    
    @staticmethod
    def get_attempt_details(attempt_id):
        """Get detailed results of a quiz attempt"""
        query = """
            SELECT 
                qa.*,
                qans.question_id,
                qans.selected_option_id,
                qans.is_correct,
                q.question_text,
                qo.option_text as selected_option_text,
                correct_opt.option_text as correct_option_text
            FROM quiz_attempts qa
            LEFT JOIN quiz_answers qans ON qa.attempt_id = qans.attempt_id
            LEFT JOIN questions q ON qans.question_id = q.question_id
            LEFT JOIN question_options qo ON qans.selected_option_id = qo.option_id
            LEFT JOIN question_options correct_opt ON q.question_id = correct_opt.question_id AND correct_opt.is_correct = TRUE
            WHERE qa.attempt_id = %s
        """
        return db.execute_query(query, (attempt_id,), fetch=True)
    
    @staticmethod
    def get_best_attempt(user_id, quiz_id):
        """Get user's best attempt for a quiz"""
        query = """
            SELECT * FROM quiz_attempts 
            WHERE user_id = %s AND quiz_id = %s 
            ORDER BY score DESC, attempted_at DESC 
            LIMIT 1
        """
        return db.execute_query(query, (user_id, quiz_id), fetch=True, fetchone=True)
