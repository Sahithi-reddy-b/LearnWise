-- ============================================
-- E-Learning Platform Database Schema
-- ============================================

-- Drop existing database if exists (BE CAREFUL IN PRODUCTION!)
DROP DATABASE IF EXISTS course_db;

-- Create database
CREATE DATABASE course_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE course_db;

-- ============================================
-- Users and Authentication
-- ============================================

CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    date_of_birth DATE,
    profile_picture VARCHAR(500),
    bio TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL,
    is_active BOOLEAN DEFAULT TRUE,
    INDEX idx_email (email)
) ENGINE=InnoDB;

-- ============================================
-- Course Structure
-- ============================================

CREATE TABLE categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL,
    description TEXT,
    icon VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE courses (
    course_id INT AUTO_INCREMENT PRIMARY KEY,
    category_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    long_description TEXT,
    instructor_name VARCHAR(150) NOT NULL,
    difficulty_level ENUM('Beginner', 'Intermediate', 'Advanced') NOT NULL,
    estimated_duration INT NOT NULL COMMENT 'Duration in hours',
    thumbnail_url VARCHAR(500),
    rating DECIMAL(3, 2) DEFAULT 0.00,
    total_enrollments INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (category_id) REFERENCES categories(category_id),
    INDEX idx_category (category_id),
    INDEX idx_difficulty (difficulty_level)
) ENGINE=InnoDB;

CREATE TABLE course_tags (
    tag_id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT NOT NULL,
    tag_name VARCHAR(50) NOT NULL,
    FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE,
    INDEX idx_course_tag (course_id, tag_name)
) ENGINE=InnoDB;

CREATE TABLE modules (
    module_id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT NOT NULL,
    module_number INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    estimated_duration INT NOT NULL COMMENT 'Duration in minutes',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE,
    UNIQUE KEY unique_module (course_id, module_number),
    INDEX idx_course (course_id)
) ENGINE=InnoDB;

CREATE TABLE lessons (
    lesson_id INT AUTO_INCREMENT PRIMARY KEY,
    module_id INT NOT NULL,
    lesson_number INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    content_type ENUM('video', 'text', 'pdf', 'interactive') NOT NULL,
    content_url VARCHAR(500),
    content_text TEXT,
    duration INT COMMENT 'Duration in minutes',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (module_id) REFERENCES modules(module_id) ON DELETE CASCADE,
    UNIQUE KEY unique_lesson (module_id, lesson_number),
    INDEX idx_module (module_id)
) ENGINE=InnoDB;

-- ============================================
-- Quizzes and Assessments
-- ============================================

CREATE TABLE quizzes (
    quiz_id INT AUTO_INCREMENT PRIMARY KEY,
    module_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    passing_score INT DEFAULT 70 COMMENT 'Percentage required to pass',
    time_limit INT COMMENT 'Time limit in minutes, NULL for no limit',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (module_id) REFERENCES modules(module_id) ON DELETE CASCADE,
    INDEX idx_module (module_id)
) ENGINE=InnoDB;

CREATE TABLE questions (
    question_id INT AUTO_INCREMENT PRIMARY KEY,
    quiz_id INT NOT NULL,
    question_text TEXT NOT NULL,
    question_type ENUM('multiple_choice', 'true_false') DEFAULT 'multiple_choice',
    points INT DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (quiz_id) REFERENCES quizzes(quiz_id) ON DELETE CASCADE,
    INDEX idx_quiz (quiz_id)
) ENGINE=InnoDB;

CREATE TABLE question_options (
    option_id INT AUTO_INCREMENT PRIMARY KEY,
    question_id INT NOT NULL,
    option_text TEXT NOT NULL,
    is_correct BOOLEAN DEFAULT FALSE,
    option_order INT NOT NULL,
    FOREIGN KEY (question_id) REFERENCES questions(question_id) ON DELETE CASCADE,
    INDEX idx_question (question_id)
) ENGINE=InnoDB;

-- ============================================
-- User Enrollments and Progress
-- ============================================

CREATE TABLE enrollments (
    enrollment_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    course_id INT NOT NULL,
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP NULL,
    status ENUM('active', 'completed', 'dropped') DEFAULT 'active',
    progress_percentage DECIMAL(5, 2) DEFAULT 0.00,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE,
    UNIQUE KEY unique_enrollment (user_id, course_id),
    INDEX idx_user (user_id),
    INDEX idx_course (course_id),
    INDEX idx_status (status)
) ENGINE=InnoDB;

CREATE TABLE lesson_progress (
    progress_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    lesson_id INT NOT NULL,
    completed BOOLEAN DEFAULT FALSE,
    time_spent INT DEFAULT 0 COMMENT 'Time spent in minutes',
    completed_at TIMESTAMP NULL,
    last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (lesson_id) REFERENCES lessons(lesson_id) ON DELETE CASCADE,
    UNIQUE KEY unique_progress (user_id, lesson_id),
    INDEX idx_user (user_id),
    INDEX idx_lesson (lesson_id)
) ENGINE=InnoDB;

CREATE TABLE quiz_attempts (
    attempt_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    quiz_id INT NOT NULL,
    score DECIMAL(5, 2) NOT NULL COMMENT 'Score as percentage',
    passed BOOLEAN DEFAULT FALSE,
    time_taken INT COMMENT 'Time taken in minutes',
    attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (quiz_id) REFERENCES quizzes(quiz_id) ON DELETE CASCADE,
    INDEX idx_user_quiz (user_id, quiz_id),
    INDEX idx_attempted_at (attempted_at)
) ENGINE=InnoDB;

CREATE TABLE quiz_answers (
    answer_id INT AUTO_INCREMENT PRIMARY KEY,
    attempt_id INT NOT NULL,
    question_id INT NOT NULL,
    selected_option_id INT NOT NULL,
    is_correct BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (attempt_id) REFERENCES quiz_attempts(attempt_id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES questions(question_id) ON DELETE CASCADE,
    FOREIGN KEY (selected_option_id) REFERENCES question_options(option_id) ON DELETE CASCADE,
    INDEX idx_attempt (attempt_id)
) ENGINE=InnoDB;

-- ============================================
-- Recommendations and Mood Tracking
-- ============================================

CREATE TABLE user_moods (
    mood_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    mood_state ENUM('motivated', 'curious', 'stressed', 'focused', 'relaxed', 'energetic', 'tired') NOT NULL,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user (user_id),
    INDEX idx_recorded_at (recorded_at)
) ENGINE=InnoDB;

CREATE TABLE course_moods (
    course_mood_id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT NOT NULL,
    mood_state ENUM('motivated', 'curious', 'stressed', 'focused', 'relaxed', 'energetic', 'tired') NOT NULL,
    relevance_score DECIMAL(3, 2) DEFAULT 1.00 COMMENT 'How relevant course is for this mood',
    FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE,
    UNIQUE KEY unique_course_mood (course_id, mood_state),
    INDEX idx_mood (mood_state)
) ENGINE=InnoDB;

CREATE TABLE viewing_history (
    history_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    course_id INT NOT NULL,
    viewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    time_spent INT DEFAULT 0 COMMENT 'Time spent in minutes',
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE,
    INDEX idx_user (user_id),
    INDEX idx_course (course_id),
    INDEX idx_viewed_at (viewed_at)
) ENGINE=InnoDB;

CREATE TABLE recommendations (
    recommendation_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    course_id INT NOT NULL,
    recommendation_type ENUM('mood_based', 'history_based', 'popularity', 'similar_users') NOT NULL,
    relevance_score DECIMAL(5, 4) DEFAULT 0.0000,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    clicked BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE,
    INDEX idx_user (user_id),
    INDEX idx_type (recommendation_type),
    INDEX idx_generated_at (generated_at)
) ENGINE=InnoDB;

-- ============================================
-- Achievements and Certificates
-- ============================================

CREATE TABLE achievements (
    achievement_id INT AUTO_INCREMENT PRIMARY KEY,
    achievement_name VARCHAR(150) NOT NULL,
    description TEXT,
    badge_icon VARCHAR(100),
    criteria TEXT NOT NULL COMMENT 'JSON or text describing how to earn',
    points INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE user_achievements (
    user_achievement_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    achievement_id INT NOT NULL,
    earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (achievement_id) REFERENCES achievements(achievement_id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_achievement (user_id, achievement_id),
    INDEX idx_user (user_id)
) ENGINE=InnoDB;

CREATE TABLE certificates (
    certificate_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    course_id INT NOT NULL,
    certificate_code VARCHAR(50) UNIQUE NOT NULL,
    issued_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE,
    UNIQUE KEY unique_certificate (user_id, course_id),
    INDEX idx_user (user_id),
    INDEX idx_code (certificate_code)
) ENGINE=InnoDB;

-- ============================================
-- Course Reviews and Ratings
-- ============================================

CREATE TABLE course_reviews (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    course_id INT NOT NULL,
    rating INT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    review_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE,
    UNIQUE KEY unique_review (user_id, course_id),
    INDEX idx_course (course_id),
    INDEX idx_rating (rating)
) ENGINE=InnoDB;

-- ============================================
-- Analytics and Statistics
-- ============================================

CREATE TABLE daily_stats (
    stat_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    stat_date DATE NOT NULL,
    total_time_spent INT DEFAULT 0 COMMENT 'Total minutes spent learning',
    lessons_completed INT DEFAULT 0,
    quizzes_taken INT DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    UNIQUE KEY unique_daily_stat (user_id, stat_date),
    INDEX idx_user_date (user_id, stat_date)
) ENGINE=InnoDB;

-- ============================================
-- Triggers for Automation
-- ============================================

-- Trigger to update course rating when a new review is added
DELIMITER //

CREATE TRIGGER update_course_rating AFTER INSERT ON course_reviews
FOR EACH ROW
BEGIN
    UPDATE courses
    SET rating = (
        SELECT AVG(rating)
        FROM course_reviews
        WHERE course_id = NEW.course_id
    )
    WHERE course_id = NEW.course_id;
END;//

-- Trigger to update enrollment progress
CREATE TRIGGER update_enrollment_progress AFTER UPDATE ON lesson_progress
FOR EACH ROW
BEGIN
    DECLARE total_lessons INT;
    DECLARE completed_lessons INT;
    DECLARE calc_progress DECIMAL(5,2);
    DECLARE course_id_val INT;
    
    -- Get course_id from lesson
    SELECT c.course_id INTO course_id_val
    FROM lessons l
    JOIN modules m ON l.module_id = m.module_id
    JOIN courses c ON m.course_id = c.course_id
    WHERE l.lesson_id = NEW.lesson_id;
    
    -- Calculate progress
    SELECT COUNT(DISTINCT l.lesson_id) INTO total_lessons
    FROM lessons l
    JOIN modules m ON l.module_id = m.module_id
    WHERE m.course_id = course_id_val;
    
    SELECT COUNT(DISTINCT lp.lesson_id) INTO completed_lessons
    FROM lesson_progress lp
    JOIN lessons l ON lp.lesson_id = l.lesson_id
    JOIN modules m ON l.module_id = m.module_id
    WHERE m.course_id = course_id_val
    AND lp.user_id = NEW.user_id
    AND lp.completed = TRUE;
    
    SET calc_progress = (completed_lessons / total_lessons) * 100;
    
    -- Update enrollment
    UPDATE enrollments
    SET progress_percentage = calc_progress,
        completed_at = IF(calc_progress >= 100, NOW(), NULL),
        status = IF(calc_progress >= 100, 'completed', 'active')
    WHERE user_id = NEW.user_id
    AND course_id = course_id_val;
END;//

-- Trigger to increment enrollment count
CREATE TRIGGER increment_enrollment_count AFTER INSERT ON enrollments
FOR EACH ROW
BEGIN
    UPDATE courses
    SET total_enrollments = total_enrollments + 1
    WHERE course_id = NEW.course_id;
END;//

DELIMITER ;

-- ============================================
-- Views for Common Queries
-- ============================================

-- View for course statistics
CREATE VIEW course_statistics AS
SELECT 
    c.course_id,
    c.title,
    c.category_id,
    cat.category_name,
    c.difficulty_level,
    c.total_enrollments,
    c.rating,
    COUNT(DISTINCT m.module_id) as total_modules,
    COUNT(DISTINCT l.lesson_id) as total_lessons,
    COUNT(DISTINCT q.quiz_id) as total_quizzes,
    SUM(m.estimated_duration) as total_duration_minutes
FROM courses c
LEFT JOIN categories cat ON c.category_id = cat.category_id
LEFT JOIN modules m ON c.course_id = m.course_id
LEFT JOIN lessons l ON m.module_id = l.module_id
LEFT JOIN quizzes q ON m.module_id = q.module_id
GROUP BY c.course_id;

-- View for user progress summary
CREATE VIEW user_progress_summary AS
SELECT 
    u.user_id,
    u.first_name,
    u.last_name,
    COUNT(DISTINCT e.course_id) as total_courses_enrolled,
    COUNT(DISTINCT CASE WHEN e.status = 'completed' THEN e.course_id END) as courses_completed,
    COUNT(DISTINCT lp.lesson_id) as total_lessons_completed,
    COUNT(DISTINCT qa.attempt_id) as total_quizzes_taken,
    AVG(qa.score) as average_quiz_score,
    SUM(lp.time_spent) as total_time_spent_minutes
FROM users u
LEFT JOIN enrollments e ON u.user_id = e.user_id
LEFT JOIN lesson_progress lp ON u.user_id = lp.user_id
LEFT JOIN quiz_attempts qa ON u.user_id = qa.user_id
GROUP BY u.user_id;

-- ============================================
-- Indexes for Performance
-- ============================================

-- Additional composite indexes for complex queries
CREATE INDEX idx_enrollment_status_progress ON enrollments(user_id, status, progress_percentage);
CREATE INDEX idx_lesson_progress_completed ON lesson_progress(user_id, completed, last_accessed);
CREATE INDEX idx_viewing_history_recent ON viewing_history(user_id, viewed_at DESC);

-- ============================================
-- End of Schema
-- ============================================
