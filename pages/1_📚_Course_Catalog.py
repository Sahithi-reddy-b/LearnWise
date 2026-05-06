import streamlit as st
from utils.auth import login_required, check_authentication, init_session_state
from models.course import Course
from models.quiz import Quiz
from models.progress import Progress
from utils.helpers import *

st.set_page_config(page_title="Course Catalog", page_icon="📚", layout="wide")

init_session_state()

if not check_authentication():
    st.warning("Please log in from the home page to access courses.")
    st.stop()

st.title("📚 Course Catalog")

# Filters
col1, col2, col3 = st.columns([2, 1, 1])

with col1:
    search_term = st.text_input("🔍 Search courses", placeholder="Enter course name or keyword...")

with col2:
    categories = Course.get_categories()
    category_options = ["All Categories"] + [cat['category_name'] for cat in categories]
    selected_category = st.selectbox("Category", category_options)

with col3:
    difficulty = st.selectbox("Difficulty", ["All Levels", "Beginner", "Intermediate", "Advanced"])

# Get category ID
category_id = None
if selected_category != "All Categories":
    category_id = next((cat['category_id'] for cat in categories if cat['category_name'] == selected_category), None)

difficulty_filter = None if difficulty == "All Levels" else difficulty

# Get courses
courses = Course.get_all_courses(
    category_id=category_id,
    difficulty=difficulty_filter,
    search_term=search_term if search_term else None
)

st.markdown(f"### Found {len(courses)} courses")

# Check if viewing a specific course
if 'selected_course' in st.session_state and st.session_state.selected_course:
    course_id = st.session_state.selected_course
    course = Course.get_course_by_id(course_id)

    if course:
        # Course header
        col1, col2 = st.columns([3, 1])

        with col1:
            st.markdown(f"## {course['title']}")
            st.markdown(f"*Instructor:* {course['instructor_name']}")
            st.markdown(f"*Category:* {course['category_name']} {course.get('category_icon', '')}")

            col_a, col_b, col_c = st.columns(3)
            with col_a:
                st.metric("Difficulty", course['difficulty_level'])
            with col_b:
                st.metric("Duration", format_duration(course['estimated_duration'] * 60))
            with col_c:
                st.metric("Rating", f"⭐ {course['rating']:.1f}")

        with col2:
            is_enrolled = Course.is_user_enrolled(st.session_state.user_id, course_id)

            if is_enrolled:
                st.success("✅ Enrolled")
                progress_data = Course.get_course_progress(st.session_state.user_id, course_id)
                if progress_data:
                    st.markdown(render_progress_bar(progress_data['progress_percentage']), unsafe_allow_html=True)
                    st.caption(f"Progress: {progress_data['progress_percentage']:.1f}%")
            else:
                if st.button("Enroll Now", key="enroll_btn", use_container_width=True):
                    Course.enroll_user(st.session_state.user_id, course_id)
                    Course.record_viewing(st.session_state.user_id, course_id)
                    st.success("Successfully enrolled!")
                    st.rerun()

        st.markdown("---")

        # Course description
        st.markdown("### About This Course")
        st.markdown(course.get('long_description', course['description']))

        # Tags
        tags = Course.get_course_tags(course_id)
        if tags:
            st.markdown("*Tags:*")
            tag_html = " ".join([
                f"<span style='background: #e9ecef; padding: 5px 10px; border-radius: 15px; margin: 2px; display: inline-block;'>{tag}</span>"
                for tag in tags])
            st.markdown(tag_html, unsafe_allow_html=True)

        st.markdown("---")

        # Course modules
        st.markdown("### 📖 Course Content")
        modules = Course.get_course_modules(course_id)

        for module in modules:
            with st.expander(
                    f"*Module {module['module_number']}: {module['title']}* ({format_duration(module['estimated_duration'])})"):
                st.markdown(f"<p style='color: inherit;'>{module['description']}</p>", unsafe_allow_html=True)

                # Get lessons
                lessons = Course.get_module_lessons(module['module_id'])

                if lessons:
                    st.markdown("*Lessons:*")
                    for lesson in lessons:
                        lesson_progress = Progress.get_lesson_progress(st.session_state.user_id, lesson['lesson_id'])
                        is_complete = lesson_progress and lesson_progress['completed']

                        col_a, col_b, col_c = st.columns([3, 1, 1])
                        with col_a:
                            status_icon = "✅" if is_complete else "⭕"
                            st.markdown(f"{status_icon} {lesson['lesson_number']}. {lesson['title']}")
                        with col_b:
                            st.caption(f"{lesson['content_type']} • {lesson.get('duration', 15)} min")
                        with col_c:
                            if is_enrolled:
                                if is_complete:
                                    st.success("✅")
                                else:
                                    if st.button("Complete", key=f"complete_{lesson['lesson_id']}",
                                                 use_container_width=True):
                                        Progress.mark_lesson_complete(st.session_state.user_id, lesson['lesson_id'],
                                                                      lesson.get('duration', 15))
                                        Progress.update_daily_stats(st.session_state.user_id, lessons_completed=1,
                                                                    time_spent=lesson.get('duration', 15))

                                        # Manually update enrollment progress
                                        from database.db_connection import db

                                        update_query = """
                                            UPDATE enrollments e
                                            SET progress_percentage = (
                                                SELECT (COUNT(DISTINCT lp.lesson_id) * 100.0 / COUNT(DISTINCT l.lesson_id))
                                                FROM modules m
                                                JOIN lessons l ON m.module_id = l.module_id
                                                LEFT JOIN lesson_progress lp ON l.lesson_id = lp.lesson_id 
                                                    AND lp.user_id = %s AND lp.completed = TRUE
                                                WHERE m.course_id = %s
                                            )
                                            WHERE e.user_id = %s AND e.course_id = %s
                                        """
                                        db.execute_query(update_query, (
                                            st.session_state.user_id, course_id, st.session_state.user_id, course_id))

                                        st.success("✅ Lesson completed!")
                                        st.rerun()

                # Get quizzes
                quizzes = Quiz.get_module_quizzes(module['module_id'])

                if quizzes:
                    st.markdown("*Quizzes:*")
                    for quiz in quizzes:
                        col_a, col_b = st.columns([3, 1])
                        with col_a:
                            st.markdown(f"📝 {quiz['title']}")
                            st.caption(
                                f"Passing score: {quiz['passing_score']}% • {quiz.get('time_limit', 'No')} time limit")
                        with col_b:
                            if is_enrolled:
                                if st.button("Take Quiz", key=f"quiz_{quiz['quiz_id']}"):
                                    st.session_state.current_quiz = quiz['quiz_id']
                                    st.switch_page("pages/3_🎯_Recommendations.py")

        st.markdown("---")

        # Reviews
        st.markdown("### ⭐ Student Reviews")
        reviews = Course.get_course_reviews(course_id, limit=5)

        if reviews:
            for review in reviews:
                st.markdown(f"{review['first_name']} {review['last_name']}** - {render_star_rating(review['rating'])}")
                st.markdown(f"{review['review_text']}")
                st.caption(format_date(review['created_at']))
                st.markdown("---")
        else:
            st.info("No reviews yet. Be the first to review this course!")

        if st.button("← Back to Catalog"):
            st.session_state.selected_course = None
            st.rerun()

else:
    # Display course grid
    if courses:
        cols = st.columns(2)
        for idx, course in enumerate(courses):
            with cols[idx % 2]:
                st.markdown(render_course_card(course), unsafe_allow_html=True)

                col_a, col_b = st.columns([1, 1])
                with col_a:
                    if st.button("View Details", key=f"view_{course['course_id']}", use_container_width=True):
                        st.session_state.selected_course = course['course_id']
                        st.rerun()

                with col_b:
                    is_enrolled = Course.is_user_enrolled(st.session_state.user_id, course['course_id'])
                    if is_enrolled:
                        st.button("✅ Enrolled", key=f"enrolled_{course['course_id']}", disabled=True,
                                  use_container_width=True)
                    else:
                        if st.button("Enroll Now", key=f"enroll_{course['course_id']}", use_container_width=True,
                                     type="primary"):
                            Course.enroll_user(st.session_state.user_id, course['course_id'])
                            st.success("Enrolled!")
                            st.rerun()

                # Add spacing between cards
                st.markdown("<div style='margin-bottom: 15px;'></div>", unsafe_allow_html=True)
    else:
        st.info("No courses found matching your criteria. Try adjusting your filters.")