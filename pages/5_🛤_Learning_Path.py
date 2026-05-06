import streamlit as st
from utils.auth import check_authentication, init_session_state
from utils.recommender import Recommender
from models.course import Course
from models.user import User
from utils.helpers import *

st.set_page_config(page_title="Learning Path", page_icon="🛤", layout="wide")

init_session_state()

if not check_authentication():
    st.warning("Please log in to generate your personalized learning path.")
    st.stop()

st.title("Your Personalized Learning Path")
st.markdown("Get a structured course sequence designed for your learning journey")

st.markdown("---")

# ===============================
# Path generation options
# ===============================
st.markdown("### Choose Your Learning Goal")

col1, col2 = st.columns(2)

with col1:
    # Get all categories
    from database.db_connection import db
    query = "SELECT * FROM categories ORDER BY category_name"
    categories = db.execute_query(query, fetch=True)

    # Mapping: category_name → category_id
    category_map = {
        "Build on my interests": None
    }

    for cat in categories:
        category_map[cat['category_name']] = cat['category_id']

    selected_option = st.selectbox(
        "Select a category or let us personalize for you",
        list(category_map.keys())
    )

with col2:
    path_length = st.slider(
        "Number of courses in path",
        min_value=3,
        max_value=8,
        value=6
    )

if st.button("Generate My Learning Path", type="primary", use_container_width=True):
    with st.spinner("Creating your personalized learning path..."):
        target_category_id = category_map[selected_option]

        learning_path = Recommender.generate_learning_path(
            st.session_state.user_id,
            target_category_id=target_category_id,
            max_courses=path_length
        )

        st.session_state.generated_path = learning_path
        st.session_state.path_category = selected_option
        st.rerun()

st.markdown("---")

# ===============================
# Display generated path
# ===============================
if 'generated_path' in st.session_state and st.session_state.generated_path:
    learning_path = st.session_state.generated_path
    path_category = st.session_state.get('path_category', 'Your Learning Journey')

    import time
    if 'path_id' not in st.session_state:
        st.session_state.path_id = int(time.time() * 1000)
    path_id = st.session_state.path_id

    st.markdown(f"## Your Path: {path_category}")
    st.caption(f"A structured sequence of {len(learning_path)} courses")

    for idx, course in enumerate(learning_path):

        if idx == 0:
            st.markdown("### Start Here")
        elif idx == len(learning_path) - 1:
            st.markdown("### Final Goal")
        else:
            st.markdown(f"### Step {idx + 1}")

        col1, col2 = st.columns([3, 1])

        with col1:
            st.markdown(f"""
            <div style='background: #6C63FF;
                        padding: 20px;
                        border-radius: 10px;
                        margin: 10px 0;
                        color: white;'>
                <h3>{course['title']}</h3>
                <p>{course['description']}</p>
                <p>
                    <strong>{course['category_name']}</strong> •
                    {course['difficulty_level'].title()} Level
                </p>
                <p>
                    Rating: {course['rating']:.1f} •
                    Modules: {course.get('total_modules', 0)} •
                    Lessons: {course.get('total_lessons', 0)}
                </p>
            </div>
            """, unsafe_allow_html=True)

            if course.get('path_reason'):
                st.info(course['path_reason'])

        with col2:
            st.markdown("<br>", unsafe_allow_html=True)

            is_enrolled = Course.is_user_enrolled(
                st.session_state.user_id,
                course['course_id']
            )

            if is_enrolled:
                st.success("Enrolled")
                if st.button(
                    "Continue",
                    key=f"continue_{path_id}_{idx}",
                    use_container_width=True
                ):
                    st.session_state.selected_course = course['course_id']
                    st.switch_page("pages/1_📚_Course_Catalog.py")
            else:
                if st.button(
                    "View Course",
                    key=f"view_{path_id}_{idx}",
                    use_container_width=True
                ):
                    st.session_state.selected_course = course['course_id']
                    st.switch_page("pages/1_📚_Course_Catalog.py")

                if st.button(
                    "Enroll Now",
                    key=f"enroll_{path_id}_{idx}",
                    use_container_width=True,
                    type="primary"
                ):
                    Course.enroll_user(
                        st.session_state.user_id,
                        course['course_id']
                    )
                    st.success("Enrolled!")
                    st.rerun()

        if idx < len(learning_path) - 1:
            st.markdown("<div style='text-align:center;font-size:30px;'>↓</div>",
                        unsafe_allow_html=True)

    st.markdown("---")

    # ===============================
    # Path summary
    # ===============================
    st.markdown("### Path Summary")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Modules",
            sum(c.get('total_modules', 0) for c in learning_path)
        )

    with col2:
        st.metric(
            "Total Lessons",
            sum(c.get('total_lessons', 0) for c in learning_path)
        )

    with col3:
        enrolled_count = sum(
            1 for c in learning_path
            if Course.is_user_enrolled(
                st.session_state.user_id,
                c['course_id']
            )
        )
        st.metric(
            "Enrolled Courses",
            f"{enrolled_count}/{len(learning_path)}"
        )

    st.markdown("---")

    # ===============================
    # Bulk enrollment
    # ===============================
    unenrolled_courses = [
        c for c in learning_path
        if not Course.is_user_enrolled(
            st.session_state.user_id,
            c['course_id']
        )
    ]

    if unenrolled_courses:
        if st.button(
            f"Enroll in All {len(unenrolled_courses)} Remaining Courses",
            type="primary",
            use_container_width=True
        ):
            for c in unenrolled_courses:
                Course.enroll_user(
                    st.session_state.user_id,
                    c['course_id']
                )
            st.success("All courses enrolled!")
            st.balloons()
            st.rerun()
    else:
        st.success("You're enrolled in all courses!")

        if st.button("Generate New Path", use_container_width=True):
            del st.session_state.generated_path
            st.rerun()

else:
    st.markdown("### Why Use Learning Paths?")
    st.info("Learning paths provide structured, goal-oriented progression.")

    st.markdown("### Your Current Enrollments")
    enrollments = Course.get_user_enrollments(st.session_state.user_id)

    if enrollments:
        for e in enrollments:
            st.markdown(f"**{e['title']}**")
            st.progress(float(e['progress_percentage']) / 100)
    else:
        st.info("No enrollments yet. Generate a learning path to begin!")
