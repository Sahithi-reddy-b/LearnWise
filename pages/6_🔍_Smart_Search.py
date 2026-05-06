import streamlit as st
from utils.auth import check_authentication, init_session_state
from utils.recommender import Recommender
from models.course import Course
from utils.helpers import *

st.set_page_config(page_title="Smart Search", page_icon="🔍", layout="wide")

init_session_state()

if not check_authentication():
    st.warning("Please log in to use smart search.")
    st.stop()

st.title("🔍 Smart Search with Explainable Recommendations")
st.markdown("Search for courses and discover why they're recommended for you")

st.markdown("---")

# Search bar
search_query = st.text_input(
    "🔎 Search for courses",
    placeholder="Try: Python, Data Science, Web Development, Machine Learning...",
    key="smart_search_input"
)

# Search filters
col1, col2, col3 = st.columns(3)

with col1:
    categories = Course.get_categories()
    category_options = ["All Categories"] + [cat['category_name'] for cat in categories]
    selected_category = st.selectbox("Category", category_options)

with col2:
    difficulty_filter = st.selectbox("Difficulty", ["All Levels", "Beginner", "Intermediate", "Advanced"])

with col3:
    sort_by = st.selectbox("Sort By", ["Relevance", "Rating", "Popularity", "Newest"])

if st.button("🔍 Search with Smart Recommendations", type="primary", use_container_width=True) or search_query:
    if search_query:
        with st.spinner("Searching and analyzing recommendations..."):
            # Get category ID
            category_id = None
            if selected_category != "All Categories":
                category_id = next(
                    (cat['category_id'] for cat in categories if cat['category_name'] == selected_category), None)

            difficulty = None if difficulty_filter == "All Levels" else difficulty_filter

            # Use semantic search for better recommendations
            courses = Course.semantic_search(
                search_term=search_query,
                category_id=category_id,
                difficulty=difficulty,
                limit=20
            )

            # Sort results
            if sort_by == "Rating":
                courses = sorted(courses, key=lambda x: x.get('rating', 0), reverse=True)
            elif sort_by == "Popularity":
                courses = sorted(courses, key=lambda x: x.get('total_enrollments', 0), reverse=True)
            elif sort_by == "Newest":
                courses = sorted(courses, key=lambda x: x.get('course_id', 0), reverse=True)

            if courses:
                st.success(f"Found {len(courses)} courses matching '{search_query}'")
                if courses[0].get('relevance_score'):
                    st.caption(
                        "📊 Results are ranked by relevance, including semantic matches based on category, tags, and content")
                st.markdown("---")

                # Display results with explanations
                for course in courses:
                    # Check if user is enrolled
                    is_enrolled = Course.is_user_enrolled(st.session_state.user_id, course['course_id'])

                    # Create expandable course card
                    with st.expander(f"{course['title']}** - {course['category_name']} • {course['difficulty_level']}",
                                     expanded=False):
                        col1, col2 = st.columns([2, 1])

                        with col1:
                            st.markdown(f"### {course['title']}")
                            st.markdown(f"{course['description']}")
                            st.markdown(f"*Category:* {course['category_icon']} {course['category_name']}")
                            st.markdown(f"*Level:* {course['difficulty_level'].title()}")

                            col_a, col_b, col_c = st.columns(3)
                            with col_a:
                                st.metric("Rating", f"⭐ {course['rating']:.1f}")
                            with col_b:
                                st.metric("Modules", course.get('total_modules', 'N/A'))
                            with col_c:
                                st.metric("Lessons", course.get('total_lessons', 'N/A'))

                            # Get course tags
                            tags = Course.get_course_tags(course['course_id'])
                            if tags:
                                st.markdown("*Tags:*")
                                tag_html = " ".join([
                                                        f"<span style='background: #e9ecef; padding: 5px 10px; border-radius: 15px; margin: 2px; display: inline-block;'>{tag}</span>"
                                                        for tag in tags])
                                st.markdown(tag_html, unsafe_allow_html=True)

                        with col2:
                            if is_enrolled:
                                st.success("✅ Already Enrolled")
                                if st.button("Continue Learning", key=f"continue_{course['course_id']}",
                                             use_container_width=True):
                                    st.session_state.selected_course = course['course_id']
                                    st.switch_page("pages/1_📚_Course_Catalog.py")
                            else:
                                if st.button("View Details", key=f"view_{course['course_id']}",
                                             use_container_width=True):
                                    st.session_state.selected_course = course['course_id']
                                    st.switch_page("pages/1_📚_Course_Catalog.py")

                                if st.button("Enroll Now", key=f"enroll_{course['course_id']}",
                                             use_container_width=True, type="primary"):
                                    Course.enroll_user(st.session_state.user_id, course['course_id'])
                                    st.success("Enrolled!")
                                    st.rerun()

                        st.markdown("---")

                        # EXPLAINABLE RECOMMENDATIONS
                        st.markdown("### 💡 Why This Course Is Recommended For You")

                        # Generate multiple explanations from different recommendation types
                        explanations = []

                        # 1. Mood-based explanation
                        mood_explanation = Recommender.get_explanation_for_recommendation(
                            st.session_state.user_id,
                            course['course_id'],
                            'mood_based'
                        )
                        if mood_explanation and mood_explanation != 'Recommended for you':
                            explanations.append(("🎭 Mood Match", mood_explanation))

                        # 2. History-based explanation
                        history_explanation = Recommender.get_explanation_for_recommendation(
                            st.session_state.user_id,
                            course['course_id'],
                            'history_based'
                        )
                        if history_explanation and history_explanation != 'Recommended for you':
                            explanations.append(("🎯 Your Interests", history_explanation))

                        # 3. Collaborative filtering explanation
                        collab_explanation = Recommender.get_explanation_for_recommendation(
                            st.session_state.user_id,
                            course['course_id'],
                            'collaborative'
                        )
                        if collab_explanation and collab_explanation != 'Recommended for you':
                            explanations.append(("👥 Similar Learners", collab_explanation))

                        # 4. Popularity explanation
                        popularity_explanation = Recommender.get_explanation_for_recommendation(
                            st.session_state.user_id,
                            course['course_id'],
                            'popularity'
                        )
                        if popularity_explanation and popularity_explanation != 'Recommended for you':
                            explanations.append(("🔥 Popular Choice", popularity_explanation))

                        # Display explanations
                        if explanations:
                            for title, explanation in explanations:
                                st.info(f"{title}:** {explanation}")
                        else:
                            st.info("💡 This course matches your search query and is available for enrollment.")

                        # Additional insights
                        st.markdown("### 📊 Course Insights")

                        col_x, col_y, col_z = st.columns(3)

                        with col_x:
                            # Calculate match score
                            match_score = 75  # Base score

                            # Get user's enrollments
                            user_enrollments = Course.get_user_enrollments(st.session_state.user_id)

                            # Check category match
                            if any(e['category_name'] == course['category_name'] for e in user_enrollments):
                                match_score += 10

                            # Check difficulty progression
                            if user_enrollments:
                                avg_difficulty = {'Beginner': 1, 'Intermediate': 2, 'Advanced': 3}
                                user_level = sum(
                                    [avg_difficulty.get(e['difficulty_level'], 1) for e in user_enrollments]) / len(
                                    user_enrollments)
                                course_level = avg_difficulty.get(course['difficulty_level'], 1)
                                if abs(user_level - course_level) <= 1:
                                    match_score += 15

                            st.metric("Match Score", f"{min(match_score, 100)}%",
                                      help="How well this course matches your profile")

                        with col_y:
                            completion_estimate = course.get('total_lessons', 20) * 15  # Estimate 15 min per lesson
                            st.metric("Est. Time", format_duration(completion_estimate * 60),
                                      help="Estimated time to complete")

                        with col_z:
                            enrollment_rate = course.get('total_enrollments', 0)
                            popularity_label = "🔥 Hot" if enrollment_rate > 100 else "👍 Popular" if enrollment_rate > 50 else "New"
                            st.metric("Status", popularity_label, help=f"{enrollment_rate} students enrolled")

                        # Similar courses recommendation
                        st.markdown("### 🔗 Similar Courses You Might Like")
                        similar_courses = Recommender.get_similar_courses(course['course_id'], st.session_state.user_id,
                                                                          limit=3)

                        if similar_courses:
                            cols_sim = st.columns(3)
                            for idx, sim_course in enumerate(similar_courses[:3]):
                                with cols_sim[idx]:
                                    st.markdown(f"{sim_course['title'][:30]}...")
                                    st.caption(f"{sim_course['category_name']} • {sim_course['difficulty_level']}")
                                    st.markdown(f"⭐ {sim_course['rating']:.1f}")
                                    if st.button("View", key=f"similar_{course['course_id']}_{sim_course['course_id']}",
                                                 use_container_width=True):
                                        st.session_state.selected_course = sim_course['course_id']
                                        st.switch_page("pages/1_📚_Course_Catalog.py")
                        else:
                            st.caption("No similar courses found")

            else:
                st.warning(f"No courses found matching '{search_query}'. Try different keywords or filters.")

                # Suggest popular courses
                st.markdown("### 🔥 Popular Courses You Might Like")
                popular = Recommender.get_popular_courses(st.session_state.user_id, limit=6)

                cols = st.columns(3)
                for idx, pop_course in enumerate(popular):
                    with cols[idx % 3]:
                        st.markdown(f"{pop_course['title']}")
                        st.caption(f"{pop_course['category_name']}")
                        st.markdown(f"⭐ {pop_course['rating']:.1f}")
                        if st.button("View", key=f"popular_{pop_course['course_id']}", use_container_width=True):
                            st.session_state.selected_course = pop_course['course_id']
                            st.switch_page("pages/1_📚_Course_Catalog.py")
    else:
        st.info("👆 Enter a search term above to find courses with personalized recommendations")

else:
    # Show trending searches and recommendations
    st.markdown("### 🎯 Quick Search Suggestions")

    col1, col2, col3, col4 = st.columns(4)

    suggestions = [
        ("Python", "🐍"),
        ("Data Science", "📊"),
        ("OOP", "🎯"),
        ("Software Development", "💻"),
        ("Business", "💼"),
        ("UI/UX", "🎨"),
        ("Personality Development", "✨"),
        ("Machine Learning", "🤖")
    ]

    for idx, (suggestion, emoji) in enumerate(suggestions):
        with [col1, col2, col3, col4][idx % 4]:
            if st.button(f"{emoji} {suggestion}", key=f"suggest_{idx}", use_container_width=True):
                st.session_state.smart_search_input = suggestion
                st.rerun()

    st.markdown("---")

    # Show personalized recommendations
    st.markdown("### 💡 Recommended For You")
    st.caption("Based on your learning history and preferences")

    dashboard_data = Recommender.get_personalized_dashboard(st.session_state.user_id)

    if dashboard_data['history_based']:
        cols = st.columns(2)
        for idx, course in enumerate(dashboard_data['history_based'][:4]):
            with cols[idx % 2]:
                st.markdown(render_course_card(course), unsafe_allow_html=True)

                # Show explanation
                explanation = Recommender.get_explanation_for_recommendation(
                    st.session_state.user_id,
                    course['course_id'],
                    'history_based'
                )
                st.caption(f"💡 {explanation}")

                if st.button("View Course", key=f"rec_{course['course_id']}", use_container_width=True):
                    st.session_state.selected_course = course['course_id']
                    st.switch_page("pages/1_📚_Course_Catalog.py")