-- Fix progress tracking triggers
-- Drop existing trigger if any
DROP TRIGGER IF EXISTS update_enrollment_progress_insert;
DROP TRIGGER IF EXISTS update_enrollment_progress_update;

DELIMITER //

-- Trigger for INSERT operations on lesson_progress
CREATE TRIGGER update_enrollment_progress_insert AFTER INSERT ON lesson_progress
FOR EACH ROW
BEGIN
    DECLARE total_lessons INT;
    DECLARE completed_lessons INT;
    DECLARE calc_progress DECIMAL(5,2);
    DECLARE course_id_val INT;

    -- Only proceed if lesson is marked complete
    IF NEW.completed = TRUE THEN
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
    END IF;
END;//

-- Trigger for UPDATE operations on lesson_progress
CREATE TRIGGER update_enrollment_progress_update AFTER UPDATE ON lesson_progress
FOR EACH ROW
BEGIN
    DECLARE total_lessons INT;
    DECLARE completed_lessons INT;
    DECLARE calc_progress DECIMAL(5,2);
    DECLARE course_id_val INT;

    -- Only proceed if completion status changed to TRUE
    IF NEW.completed = TRUE AND (OLD.completed = FALSE OR OLD.completed IS NULL) THEN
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
    END IF;
END;//

DELIMITER ;