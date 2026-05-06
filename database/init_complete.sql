-- ============================================
-- COMPLETE DATABASE INITIALIZATION SCRIPT
-- Run this file to set up the entire database
-- ============================================
-- Usage: mysql -u root -p < database/init_complete.sql
-- ============================================

-- Create and use database
DROP DATABASE IF EXISTS course_db;
CREATE DATABASE course_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE course_db;

-- Source the schema
SOURCE schema.sql;

-- Optionally source sample data (comment out if not needed)
SOURCE sample_data.sql;

-- Display success message
SELECT 'Database initialization completed successfully!' as Status,
       'You can now run the application with: streamlit run app.py' as NextStep;

-- Show table summary
SELECT 'Database Summary' as Info;
SELECT TABLE_NAME as 'Tables Created', TABLE_ROWS as 'Estimated Rows'
FROM information_schema.TABLES 
WHERE TABLE_SCHEMA = 'course_db'
ORDER BY TABLE_NAME;
