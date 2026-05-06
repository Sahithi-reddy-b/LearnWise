-- ============================================
-- Sample Data for E-Learning Platform
-- ============================================

USE course_db;

-- ============================================
-- Sample Categories
-- ============================================

INSERT INTO categories (category_name, description, icon) VALUES
('Programming', 'Learn various programming languages and software development', '💻'),
('Data Science', 'Master data analysis, machine learning, and AI', '📊'),
('Business', 'Develop business acumen and management skills', '💼'),
('Design', 'Creative design, UI/UX, and digital arts', '🎨'),
('Marketing', 'Digital marketing, SEO, and social media strategies', '📱'),
('Personal Development', 'Improve productivity and soft skills', '🌱'),
('Languages', 'Learn new languages and communication', '🌍'),
('Health & Fitness', 'Wellness, exercise, and healthy living', '💪');

-- ============================================
-- Sample Users (Password: password123 for all)
-- ============================================
-- WARNING: Plain passwords for DEVELOPMENT/TESTING ONLY!
-- In production, ALWAYS use bcrypt hashed passwords!

INSERT INTO users (email, password_hash, first_name, last_name, date_of_birth, bio) VALUES
('john.doe@email.com', 'password123', 'John', 'Doe', '1995-03-15', 'Passionate learner and tech enthusiast'),
('jane.smith@email.com', 'password123', 'Jane', 'Smith', '1998-07-22', 'Data scientist exploring new technologies'),
('mike.johnson@email.com', 'password123', 'Mike', 'Johnson', '1992-11-08', 'Business analyst and lifelong learner'),
('sarah.williams@email.com', 'password123', 'Sarah', 'Williams', '1997-05-30', 'Creative designer with a passion for UX'),
('david.brown@email.com', 'password123', 'David', 'Brown', '1994-09-12', 'Marketing professional seeking growth');

-- ============================================
-- Sample Courses
-- ============================================

INSERT INTO courses (category_id, title, description, long_description, instructor_name, difficulty_level, estimated_duration, rating) VALUES
-- Programming Courses
(1, 'Python for Beginners', 'Master Python programming from scratch', 'Learn Python programming with hands-on projects. Cover variables, data types, functions, OOP, and more. Build real-world applications and gain confidence in coding.', 'Dr. Emily Chen', 'Beginner', 40, 4.7),
(1, 'Advanced JavaScript & Web Development', 'Build modern web applications with JavaScript', 'Dive deep into JavaScript, ES6+, async programming, DOM manipulation, and modern frameworks. Create interactive web applications and master front-end development.', 'Prof. James Wilson', 'Advanced', 60, 4.8),
(1, 'Full Stack Development with React & Node', 'Complete web development bootcamp', 'Become a full-stack developer! Learn React, Node.js, Express, MongoDB, authentication, deployment, and build production-ready applications.', 'Maria Rodriguez', 'Intermediate', 80, 4.9),
(1, 'Java Programming Masterclass', 'Comprehensive Java development course', 'Master Java from basics to advanced concepts. Learn OOP, collections, multithreading, Spring Boot, and build enterprise applications.', 'Dr. Robert Taylor', 'Intermediate', 70, 4.6),

-- Data Science Courses
(2, 'Data Science with Python', 'Complete data science and machine learning', 'Learn pandas, NumPy, matplotlib, scikit-learn, and build ML models. Master data analysis, visualization, and predictive modeling.', 'Dr. Aisha Patel', 'Intermediate', 65, 4.8),
(2, 'Machine Learning A-Z', 'Hands-on machine learning and AI', 'Build ML models using Python and R. Cover regression, classification, clustering, deep learning, and deploy AI solutions.', 'Prof. Michael Chang', 'Advanced', 75, 4.9),
(2, 'SQL for Data Analysis', 'Master SQL and database management', 'Learn SQL from basics to advanced queries. Work with MySQL, PostgreSQL, joins, subqueries, and optimize database performance.', 'Linda Martinez', 'Beginner', 30, 4.5),
(2, 'Deep Learning & Neural Networks', 'Advanced AI and neural networks', 'Master TensorFlow, Keras, CNNs, RNNs, and build sophisticated AI models. Work on computer vision and NLP projects.', 'Dr. Kevin Zhang', 'Advanced', 85, 4.7),

-- Business Courses
(3, 'MBA Essentials', 'Core business management principles', 'Learn strategic management, finance, marketing, operations, and leadership. Gain comprehensive business knowledge.', 'Prof. Richard Anderson', 'Intermediate', 50, 4.6),
(3, 'Project Management Professional', 'Master project management techniques', 'Learn Agile, Scrum, waterfall methodologies. Manage teams, budgets, timelines, and deliver successful projects.', 'Jennifer Lee', 'Intermediate', 45, 4.7),
(3, 'Financial Analysis & Modeling', 'Corporate finance and valuation', 'Master financial statements, DCF, valuation models, and investment analysis. Build Excel models for decision making.', 'Dr. Thomas White', 'Advanced', 55, 4.8),

-- Design Courses
(4, 'UI/UX Design Fundamentals', 'Create beautiful and functional designs', 'Learn design thinking, wireframing, prototyping, user research, and create stunning user interfaces with Figma.', 'Alex Turner', 'Beginner', 35, 4.7),
(4, 'Graphic Design Masterclass', 'Professional graphic design skills', 'Master Adobe Creative Suite, typography, color theory, branding, and create professional designs for print and digital.', 'Sophie Martin', 'Intermediate', 50, 4.6),
(4, 'Motion Graphics & Animation', 'Bring designs to life with animation', 'Learn After Effects, create stunning motion graphics, animate logos, and produce professional video content.', 'Carlos Rivera', 'Advanced', 60, 4.8),

-- Marketing Courses
(5, 'Digital Marketing Complete Course', 'Master all aspects of digital marketing', 'Learn SEO, SEM, social media marketing, content marketing, email campaigns, and analytics. Grow any business online.', 'Rachel Green', 'Beginner', 40, 4.7),
(5, 'Social Media Marketing Mastery', 'Build and grow social media presence', 'Master Facebook, Instagram, LinkedIn, Twitter marketing. Create engaging content and run successful ad campaigns.', 'Marcus Johnson', 'Beginner', 30, 4.5),
(5, 'SEO & Content Marketing', 'Rank higher and drive organic traffic', 'Learn keyword research, on-page SEO, link building, content strategy, and boost website rankings on Google.', 'Emma Davis', 'Intermediate', 35, 4.6),

-- Personal Development
(6, 'Productivity & Time Management', 'Master productivity and achieve more', 'Learn proven time management techniques, goal setting, habit formation, and maximize your productivity.', 'Dr. Steven Harris', 'Beginner', 20, 4.5),
(6, 'Public Speaking & Communication', 'Become a confident speaker', 'Overcome fear, deliver powerful presentations, improve body language, and communicate effectively in any situation.', 'Patricia Moore', 'Beginner', 25, 4.7),
(6, 'Leadership & Team Management', 'Lead teams to success', 'Develop leadership skills, emotional intelligence, conflict resolution, and inspire high-performing teams.', 'Daniel Clark', 'Intermediate', 40, 4.8);

-- ============================================
-- Course Tags
-- ============================================

INSERT INTO course_tags (course_id, tag_name) VALUES
-- Python tags
(1, 'Python'), (1, 'Programming'), (1, 'Beginner-Friendly'),
-- JavaScript tags
(2, 'JavaScript'), (2, 'Web Development'), (2, 'ES6'),
-- Full Stack tags
(3, 'React'), (3, 'Node.js'), (3, 'Full Stack'), (3, 'MongoDB'),
-- Java tags
(4, 'Java'), (4, 'Spring Boot'), (4, 'Backend'),
-- Data Science tags
(5, 'Python'), (5, 'Machine Learning'), (5, 'Data Analysis'),
-- ML tags
(6, 'AI'), (6, 'Machine Learning'), (6, 'Deep Learning'),
-- SQL tags
(7, 'SQL'), (7, 'Database'), (7, 'MySQL'),
-- Deep Learning tags
(8, 'TensorFlow'), (8, 'Neural Networks'), (8, 'AI');

-- ============================================
-- Modules for Courses
-- ============================================

-- Python for Beginners Modules
INSERT INTO modules (course_id, module_number, title, description, estimated_duration) VALUES
(1, 1, 'Python Basics', 'Introduction to Python, installation, and first program', 180),
(1, 2, 'Data Types and Variables', 'Working with numbers, strings, lists, and dictionaries', 240),
(1, 3, 'Control Flow', 'If statements, loops, and logical operators', 200),
(1, 4, 'Functions and Modules', 'Creating reusable code and importing libraries', 220),
(1, 5, 'Object-Oriented Programming', 'Classes, objects, inheritance, and polymorphism', 300),
(1, 6, 'File Handling and Projects', 'Working with files and building real projects', 260);

-- JavaScript Modules
INSERT INTO modules (course_id, module_number, title, description, estimated_duration) VALUES
(2, 1, 'Modern JavaScript Fundamentals', 'ES6+ features, arrow functions, destructuring', 240),
(2, 2, 'DOM Manipulation', 'Working with HTML elements dynamically', 200),
(2, 3, 'Asynchronous JavaScript', 'Promises, async/await, and fetch API', 280),
(2, 4, 'JavaScript Design Patterns', 'Advanced patterns and best practices', 320),
(2, 5, 'Testing and Debugging', 'Writing tests and debugging techniques', 260);

-- Data Science Modules
INSERT INTO modules (course_id, module_number, title, description, estimated_duration) VALUES
(5, 1, 'Python for Data Science', 'NumPy, Pandas, and data manipulation', 300),
(5, 2, 'Data Visualization', 'Matplotlib, Seaborn, and visual storytelling', 280),
(5, 3, 'Statistical Analysis', 'Descriptive and inferential statistics', 320),
(5, 4, 'Machine Learning Basics', 'Supervised and unsupervised learning', 400),
(5, 5, 'Real-World Projects', 'End-to-end data science projects', 380);

-- UI/UX Design Modules
INSERT INTO modules (course_id, module_number, title, description, estimated_duration) VALUES
(12, 1, 'Design Thinking', 'Understanding user-centered design process', 200),
(12, 2, 'Wireframing and Prototyping', 'Creating wireframes and interactive prototypes', 240),
(12, 3, 'Visual Design Principles', 'Color theory, typography, and layout', 220),
(12, 4, 'User Research', 'Conducting research and usability testing', 260),
(12, 5, 'Figma Mastery', 'Advanced Figma techniques and workflows', 280);

-- ============================================
-- Lessons
-- ============================================

-- Python Module 1 Lessons
INSERT INTO lessons (module_id, lesson_number, title, content_type, content_text, duration) VALUES
(1, 1, 'Introduction to Programming', 'video', 'Welcome to Python programming! In this lesson, we explore what programming is and why Python is great for beginners.', 15),
(1, 2, 'Installing Python', 'text', '# Installing Python\n\nDownload Python from python.org and follow the installation wizard. Make sure to check "Add to PATH" during installation.', 10),
(1, 3, 'Your First Python Program', 'video', 'Write your first "Hello, World!" program and understand basic syntax.', 20),
(1, 4, 'Python IDE Setup', 'text', '# Setting Up Your Development Environment\n\nWe recommend using VS Code or PyCharm for Python development.', 15),
(1, 5, 'Variables and Print Function', 'video', 'Learn how to create variables and display output using print().', 25);

-- Python Module 2 Lessons
INSERT INTO lessons (module_id, lesson_number, title, content_type, content_text, duration) VALUES
(2, 1, 'Numbers in Python', 'video', 'Work with integers, floats, and arithmetic operations.', 20),
(2, 2, 'Strings and String Methods', 'video', 'Master string manipulation and formatting techniques.', 30),
(2, 3, 'Lists and List Operations', 'video', 'Learn about Python lists and common operations.', 35),
(2, 4, 'Dictionaries and Sets', 'video', 'Understand key-value pairs and unique collections.', 30),
(2, 5, 'Type Conversion', 'text', '# Type Conversion in Python\n\nLearn how to convert between different data types using int(), str(), float().', 15);

-- Data Science Module 1 Lessons
INSERT INTO lessons (module_id, lesson_number, title, content_type, content_text, duration) VALUES
(11, 1, 'NumPy Introduction', 'video', 'Get started with NumPy arrays and operations.', 30),
(11, 2, 'Pandas DataFrames', 'video', 'Learn to work with tabular data using Pandas.', 40),
(11, 3, 'Data Cleaning', 'video', 'Handle missing data and clean datasets.', 35),
(11, 4, 'Data Transformation', 'video', 'Transform and reshape data for analysis.', 30);

-- UI/UX Design Module 1 Lessons
INSERT INTO lessons (module_id, lesson_number, title, content_type, content_text, duration) VALUES
(16, 1, 'What is Design Thinking?', 'video', 'Introduction to the design thinking process and methodology.', 18),
(16, 2, 'User Empathy and Research', 'video', 'Learn how to understand and empathize with users.', 25),
(16, 3, 'Problem Definition', 'text', '# Defining the Problem\n\nLearn techniques to properly define user problems and pain points.', 23),
(16, 4, 'Ideation Techniques', 'video', 'Brainstorming and ideation methods for creative solutions.', 22),
(16, 5, 'Prototyping Basics', 'video', 'Create your first low-fidelity prototypes.', 28);

-- ============================================
-- Quizzes
-- ============================================

-- Python Module 1 Quiz
INSERT INTO quizzes (module_id, title, description, passing_score, time_limit) VALUES
(1, 'Python Basics Quiz', 'Test your understanding of Python fundamentals', 70, 15),
(2, 'Data Types Mastery Quiz', 'Assess your knowledge of Python data types', 70, 20),
(3, 'Control Flow Challenge', 'Test your understanding of if statements and loops', 75, 15);

-- ============================================
-- Questions and Options
-- ============================================

-- Quiz 1 Questions
INSERT INTO questions (quiz_id, question_text, question_type, points) VALUES
(1, 'What is the correct file extension for Python files?', 'multiple_choice', 1),
(1, 'Which function is used to display output in Python?', 'multiple_choice', 1),
(1, 'Python is case-sensitive', 'true_false', 1),
(1, 'Which symbol is used for comments in Python?', 'multiple_choice', 1);

-- Quiz 1 Options
INSERT INTO question_options (question_id, option_text, is_correct, option_order) VALUES
-- Question 1 options
(1, '.py', TRUE, 1),
(1, '.python', FALSE, 2),
(1, '.pt', FALSE, 3),
(1, '.pyt', FALSE, 4),
-- Question 2 options
(2, 'echo()', FALSE, 1),
(2, 'print()', TRUE, 2),
(2, 'display()', FALSE, 3),
(2, 'show()', FALSE, 4),
-- Question 3 options (true/false)
(3, 'True', TRUE, 1),
(3, 'False', FALSE, 2),
-- Question 4 options
(4, '//', FALSE, 1),
(4, '#', TRUE, 2),
(4, '/*', FALSE, 3),
(4, '--', FALSE, 4);

-- Quiz 2 Questions
INSERT INTO questions (quiz_id, question_text, question_type, points) VALUES
(2, 'Which data type is used to store text in Python?', 'multiple_choice', 1),
(2, 'Lists in Python are mutable', 'true_false', 1),
(2, 'What is the output of: type([])?', 'multiple_choice', 1);

INSERT INTO question_options (question_id, option_text, is_correct, option_order) VALUES
-- Question 5 options
(5, 'int', FALSE, 1),
(5, 'str', TRUE, 2),
(5, 'text', FALSE, 3),
(5, 'char', FALSE, 4),
-- Question 6 options
(6, 'True', TRUE, 1),
(6, 'False', FALSE, 2),
-- Question 7 options
(7, '<class "array">', FALSE, 1),
(7, '<class "list">', TRUE, 2),
(7, '<type "list">', FALSE, 3),
(7, 'list', FALSE, 4);

-- ============================================
-- Enrollments
-- ============================================

INSERT INTO enrollments (user_id, course_id, enrolled_at, status, progress_percentage) VALUES
(1, 1, '2024-01-15 10:00:00', 'active', 45.50),
(1, 5, '2024-01-20 14:30:00', 'active', 20.00),
(2, 2, '2024-02-01 09:00:00', 'active', 60.00),
(2, 5, '2024-02-05 11:00:00', 'active', 75.50),
(3, 3, '2024-02-10 13:00:00', 'active', 30.00),
(3, 9, '2024-02-12 10:00:00', 'active', 15.00),
(4, 12, '2024-02-15 15:00:00', 'active', 80.00),
(5, 14, '2024-02-18 16:00:00', 'active', 25.00);

-- ============================================
-- Lesson Progress
-- ============================================

INSERT INTO lesson_progress (user_id, lesson_id, completed, time_spent, completed_at) VALUES
-- User 1 progress
(1, 1, TRUE, 15, '2024-01-15 10:30:00'),
(1, 2, TRUE, 12, '2024-01-15 11:00:00'),
(1, 3, TRUE, 22, '2024-01-16 10:00:00'),
(1, 4, TRUE, 18, '2024-01-16 11:00:00'),
(1, 5, FALSE, 10, NULL),
-- User 2 progress
(2, 6, TRUE, 22, '2024-02-01 10:00:00'),
(2, 7, TRUE, 32, '2024-02-01 11:00:00'),
(2, 8, TRUE, 38, '2024-02-02 10:00:00'),
-- User 4 progress on UI/UX
(4, 16, TRUE, 18, '2024-02-15 16:00:00'),
(4, 17, TRUE, 25, '2024-02-16 10:00:00'),
(4, 18, TRUE, 23, '2024-02-16 14:00:00');

-- ============================================
-- Quiz Attempts
-- ============================================

INSERT INTO quiz_attempts (user_id, quiz_id, score, passed, time_taken, attempted_at) VALUES
(1, 1, 85.50, TRUE, 12, '2024-01-17 15:00:00'),
(1, 2, 92.00, TRUE, 15, '2024-01-20 16:00:00'),
(2, 1, 78.00, TRUE, 13, '2024-02-02 11:00:00'),
(4, 1, 65.00, FALSE, 14, '2024-02-16 15:00:00'),
(4, 1, 88.00, TRUE, 11, '2024-02-17 10:00:00');

-- ============================================
-- User Moods
-- ============================================

INSERT INTO user_moods (user_id, mood_state, recorded_at) VALUES
(1, 'focused', '2024-11-24 09:00:00'),
(1, 'motivated', '2024-11-23 10:00:00'),
(2, 'curious', '2024-11-24 08:30:00'),
(3, 'stressed', '2024-11-24 14:00:00'),
(4, 'relaxed', '2024-11-24 11:00:00'),
(5, 'energetic', '2024-11-24 10:30:00');

-- ============================================
-- Course Moods (Mapping courses to moods)
-- ============================================

INSERT INTO course_moods (course_id, mood_state, relevance_score) VALUES
-- Programming courses for focused mood
(1, 'focused', 0.95),
(2, 'focused', 0.90),
(4, 'focused', 0.92),
-- Data Science for motivated mood
(5, 'motivated', 0.95),
(6, 'motivated', 0.90),
(8, 'motivated', 0.88),
-- Design for relaxed/curious mood
(12, 'relaxed', 0.85),
(13, 'curious', 0.90),
(14, 'curious', 0.88),
-- Marketing for energetic mood
(15, 'energetic', 0.90),
(16, 'energetic', 0.85),
-- Personal dev for stressed mood
(18, 'stressed', 0.95),
(19, 'stressed', 0.90);

-- ============================================
-- Viewing History
-- ============================================

INSERT INTO viewing_history (user_id, course_id, viewed_at, time_spent) VALUES
(1, 1, '2024-11-20 10:00:00', 45),
(1, 5, '2024-11-21 14:00:00', 30),
(1, 7, '2024-11-22 09:00:00', 15),
(2, 2, '2024-11-21 11:00:00', 60),
(2, 5, '2024-11-22 15:00:00', 55),
(3, 3, '2024-11-23 10:00:00', 40),
(4, 12, '2024-11-23 16:00:00', 70),
(5, 14, '2024-11-24 09:00:00', 35);

-- ============================================
-- Achievements
-- ============================================

INSERT INTO achievements (achievement_name, description, badge_icon, criteria, points) VALUES
('First Step', 'Complete your first lesson', '🎯', 'Complete 1 lesson', 10),
('Quick Learner', 'Complete 10 lessons', '⚡', 'Complete 10 lessons', 50),
('Quiz Master', 'Pass 5 quizzes with 80% or higher', '🏆', 'Pass 5 quizzes with score >= 80', 100),
('Course Champion', 'Complete your first course', '🎓', 'Complete 1 full course', 200),
('Dedicated Student', 'Study for 7 days in a row', '🔥', 'Log in and study for 7 consecutive days', 150),
('Overachiever', 'Complete 5 courses', '⭐', 'Complete 5 full courses', 500);

-- ============================================
-- User Achievements
-- ============================================

INSERT INTO user_achievements (user_id, achievement_id, earned_at) VALUES
(1, 1, '2024-01-15 10:30:00'),
(1, 2, '2024-01-20 15:00:00'),
(2, 1, '2024-02-01 10:00:00'),
(4, 1, '2024-02-15 16:00:00');

-- ============================================
-- Course Reviews
-- ============================================

INSERT INTO course_reviews (user_id, course_id, rating, review_text, created_at) VALUES
(1, 1, 5, 'Excellent course for beginners! The instructor explains everything clearly.', '2024-01-25 10:00:00'),
(2, 2, 5, 'Great content and very practical. Learned a lot about modern JavaScript.', '2024-02-10 14:00:00'),
(2, 5, 4, 'Good course but could use more hands-on projects.', '2024-02-15 11:00:00'),
(3, 3, 5, 'Comprehensive full stack course. Highly recommended!', '2024-02-20 16:00:00'),
(4, 12, 5, 'Amazing design course! Changed my perspective on UX.', '2024-02-25 10:00:00');

-- ============================================
-- Daily Stats
-- ============================================

INSERT INTO daily_stats (user_id, stat_date, total_time_spent, lessons_completed, quizzes_taken) VALUES
(1, '2024-11-20', 60, 3, 1),
(1, '2024-11-21', 45, 2, 0),
(1, '2024-11-22', 30, 1, 1),
(2, '2024-11-21', 75, 4, 1),
(2, '2024-11-22', 90, 3, 0),
(4, '2024-11-23', 95, 5, 2);

-- ============================================
-- End of Sample Data
-- ============================================

SELECT 'Sample data loaded successfully!' as message;