import streamlit as st
from utils.auth import check_authentication, init_session_state
from utils.recommender import Recommender
from models.user import User
from models.quiz import Quiz
from utils.helpers import *

st.set_page_config(page_title="Recommendations", page_icon="🎯", layout="wide")

init_session_state()

if not check_authentication():
    st.warning("Please log in to get personalized recommendations.")
    st.stop()

# Check if there's a quiz to take
if 'current_quiz' in st.session_state and st.session_state.current_quiz:
    quiz_id = st.session_state.current_quiz
    quiz = Quiz.get_quiz_by_id(quiz_id)

    if quiz:
        st.title(f"📝 {quiz['title']}")
        st.markdown(f"*Course:* {quiz['course_title']} • *Module:* {quiz['module_title']}")
        st.markdown(f"*Passing Score:* {quiz['passing_score']}%")

        if quiz['time_limit']:
            st.warning(f"⏰ Time Limit: {quiz['time_limit']} minutes")

        st.markdown("---")

        # Get questions
        questions = Quiz.get_quiz_questions(quiz_id)

        if not questions:
            st.error("No questions found for this quiz.")
        else:
            # Quiz form
            with st.form("quiz_form"):
                st.markdown("### Questions")

                answers = {}

                for idx, question in enumerate(questions, 1):
                    st.markdown(f"*Question {idx}:* {question['question_text']}")

                    if question['question_type'] == 'multiple_choice':
                        options = question['options']
                        option_labels = [opt['option_text'] for opt in options]

                        selected = st.radio(
                            f"Select your answer for Question {idx}",
                            options=range(len(option_labels)),
                            format_func=lambda x: option_labels[x],
                            key=f"q_{question['question_id']}",
                            label_visibility="collapsed"
                        )

                        if selected is not None:
                            answers[question['question_id']] = options[selected]['option_id']

                    st.markdown("---")

                col1, col2 = st.columns([1, 3])

                with col1:
                    submit = st.form_submit_button("Submit Quiz", use_container_width=True)

                with col2:
                    if st.form_submit_button("Cancel", use_container_width=True):
                        st.session_state.current_quiz = None
                        st.rerun()

                if submit:
                    if len(answers) < len(questions):
                        st.warning("Please answer all questions before submitting.")
                    else:
                        # Submit quiz
                        result = Quiz.submit_quiz(st.session_state.user_id, quiz_id, answers)

                        st.markdown("---")
                        st.markdown("## 🎯 Quiz Results")

                        if result['passed']:
                            st.success(f"🎉 Congratulations! You passed with {result['score']:.1f}%")
                        else:
                            st.error(f"You scored {result['score']:.1f}%. Keep trying!")

                        st.markdown(
                            f"*Score:* {result['earned_points']}/{result['total_points']} points ({result['score']:.1f}%)")
                        st.markdown(f"*Passing Score:* {quiz['passing_score']}%")

                        # Update daily stats
                        from models.progress import Progress

                        Progress.update_daily_stats(st.session_state.user_id, quizzes_taken=1)

                        col1, col2 = st.columns(2)

                        with col1:
                            if st.button("View Detailed Results"):
                                st.session_state.view_attempt = result['attempt_id']
                                st.rerun()

                        with col2:
                            if st.button("Back to Course"):
                                st.session_state.current_quiz = None
                                st.rerun()
    else:
        st.error("Quiz not found.")
        st.session_state.current_quiz = None

else:
    # Recommendations page
    st.title("🎯 Personalized Recommendations")

    # Time-based recommendations
    st.markdown("### ⏰ How much time do you have?")
    st.caption("Get courses that fit your available time")

    time_col1, time_col2, time_col3, time_col4, time_col5 = st.columns(5)

    time_options = [
        ("20 min", 20, "⚡"),
        ("30 min", 30, "🕐"),
        ("1 hour", 60, "⏱"),
        ("2 hours", 120, "📚"),
        ("Full course", 1000, "🎓")
    ]

    selected_time = None
    time_cols = [time_col1, time_col2, time_col3, time_col4, time_col5]

    for col, (label, minutes, icon) in zip(time_cols, time_options):
        with col:
            if st.button(f"{icon}\n{label}", key=f"time_{minutes}", use_container_width=True):
                selected_time = minutes

    if selected_time:
        time_label = time_options[[t[1] for t in time_options].index(selected_time)][0]
        time_icon = time_options[[t[1] for t in time_options].index(selected_time)][2]

        st.markdown(f"### {time_icon} Perfect for {time_label}")
        if selected_time <= 30:
            st.caption("Showing courses with bite-sized lessons you can complete in your available time")
        elif selected_time <= 60:
            st.caption("Continue your enrolled courses or start new modules")
        else:
            st.caption("Dive deep into courses with dedicated learning sessions")

        time_courses = Recommender.get_time_based_recommendations(st.session_state.user_id, selected_time, limit=6)

        if time_courses:
            cols = st.columns(2)
            for idx, course in enumerate(time_courses):
                with cols[idx % 2]:
                    st.markdown(render_course_card(course), unsafe_allow_html=True)

                    # Show time explanation
                    if 'time_explanation' in course:
                        st.caption(f"⏰ {course['time_explanation']}")

                    col_a, col_b = st.columns([1, 1])

                    with col_a:
                        if st.button("View Details", key=f"time_view_{course['course_id']}"):
                            Recommender.track_recommendation_click(st.session_state.user_id, course['course_id'])
                            st.session_state.selected_course = course['course_id']
                            st.switch_page("pages/1_📚_Course_Catalog.py")

                    with col_b:
                        from models.course import Course

                        is_enrolled = Course.is_user_enrolled(st.session_state.user_id, course['course_id'])
                        if is_enrolled:
                            st.success("Enrolled ✓")
                        else:
                            if st.button("Enroll", key=f"time_enroll_{course['course_id']}"):
                                Course.enroll_user(st.session_state.user_id, course['course_id'])
                                st.success("Enrolled!")
                                st.rerun()
        else:
            st.info(f"No courses available right now. Try browsing all courses in the Course Catalog.")

        st.markdown("---")

    # Mood selector
    st.markdown("### How are you feeling today?")
    st.caption("We'll recommend courses based on your mood")

    col1, col2, col3, col4, col5, col6, col7 = st.columns(7)

    moods = ['motivated', 'curious', 'stressed', 'focused', 'relaxed', 'energetic']
    mood_cols = [col1, col2, col3, col4, col5, col6, col7]

    selected_mood = None

    for col, mood in zip(mood_cols, moods):
        with col:
            if st.button(f"{mood.title()}", key=f"mood_rec_{mood}", use_container_width=True):
                selected_mood = mood
                User.record_mood(st.session_state.user_id, mood)

    st.markdown("---")

    # Get current mood
    current_mood_data = User.get_latest_mood(st.session_state.user_id)
    current_mood = current_mood_data['mood_state'] if current_mood_data else 'curious'

    if selected_mood:
        current_mood = selected_mood

    # Mood-based recommendations
    st.markdown(f"### {get_mood_emoji(current_mood)} Courses for Your {current_mood.title()} Mood")
    st.caption(get_mood_description(current_mood))

    mood_recommendations = Recommender.get_mood_based_recommendations(st.session_state.user_id, limit=6)

    if mood_recommendations['courses']:
        cols = st.columns(2)
        for idx, course in enumerate(mood_recommendations['courses']):
            with cols[idx % 2]:
                st.markdown(render_course_card(course), unsafe_allow_html=True)

                col_a, col_b = st.columns([1, 1])

                with col_a:
                    if st.button("View Details", key=f"mood_view_{course['course_id']}"):
                        Recommender.track_recommendation_click(st.session_state.user_id, course['course_id'])
                        st.session_state.selected_course = course['course_id']
                        st.switch_page("pages/1_📚_Course_Catalog.py")

                with col_b:
                    from models.course import Course

                    is_enrolled = Course.is_user_enrolled(st.session_state.user_id, course['course_id'])
                    if is_enrolled:
                        st.success("Enrolled ✓")
                    else:
                        if st.button("Enroll", key=f"mood_enroll_{course['course_id']}"):
                            Course.enroll_user(st.session_state.user_id, course['course_id'])
                            st.success("Enrolled!")
                            st.rerun()
    else:
        st.info("No recommendations available for this mood yet.")

    st.markdown("---")

    # ML-powered recommendations
    st.markdown("### 🤖 AI-Powered Recommendations")
    st.caption("Machine learning predictions based on your learning patterns and similar users")

    ml_recommendations = Recommender.get_ml_personalized_recommendations(st.session_state.user_id, limit=6)

    if ml_recommendations:
        cols = st.columns(2)
        for idx, course in enumerate(ml_recommendations):
            with cols[idx % 2]:
                st.markdown(render_course_card(course), unsafe_allow_html=True)

                # Show ML prediction score if available
                if 'ml_score' in course:
                    st.caption(f"🎯 AI Match Score: {course['ml_score']:.2f}/5.0")
                elif 'similarity_score' in course:
                    st.caption(f"🎯 Content Match: {course['similarity_score'] * 100:.0f}%")

                col_a, col_b = st.columns([1, 1])

                with col_a:
                    if st.button("View Details", key=f"ml_view_{course['course_id']}"):
                        Recommender.track_recommendation_click(st.session_state.user_id, course['course_id'])
                        st.session_state.selected_course = course['course_id']
                        st.switch_page("pages/1_📚_Course_Catalog.py")

                with col_b:
                    from models.course import Course

                    is_enrolled = Course.is_user_enrolled(st.session_state.user_id, course['course_id'])
                    if is_enrolled:
                        st.success("Enrolled ✓")
                    else:
                        if st.button("Enroll", key=f"ml_enroll_{course['course_id']}"):
                            Course.enroll_user(st.session_state.user_id, course['course_id'])
                            st.success("Enrolled!")
                            st.rerun()
    else:
        st.info("Keep learning! More AI recommendations will appear as you engage with courses.")

    st.markdown("---")

    # History-based recommendations
    st.markdown("### 📚 Based on Your Learning History")

    history_recommendations = Recommender.get_history_based_recommendations(st.session_state.user_id, limit=6)

    if history_recommendations:
        cols = st.columns(2)
        for idx, course in enumerate(history_recommendations):
            with cols[idx % 2]:
                st.markdown(render_course_card(course), unsafe_allow_html=True)

                col_a, col_b = st.columns([1, 1])

                with col_a:
                    if st.button("View Details", key=f"hist_view_{course['course_id']}"):
                        Recommender.track_recommendation_click(st.session_state.user_id, course['course_id'])
                        st.session_state.selected_course = course['course_id']
                        st.switch_page("pages/1_📚_Course_Catalog.py")

                with col_b:
                    from models.course import Course

                    is_enrolled = Course.is_user_enrolled(st.session_state.user_id, course['course_id'])
                    if is_enrolled:
                        st.success("Enrolled ✓")
                    else:
                        if st.button("Enroll", key=f"hist_enroll_{course['course_id']}"):
                            Course.enroll_user(st.session_state.user_id, course['course_id'])
                            st.success("Enrolled!")
                            st.rerun()
    else:
        st.info("Start taking courses to get personalized recommendations!")

    st.markdown("---")

    # Collaborative filtering recommendations
    st.markdown("### 👥 Learners Like You Also Enrolled In")
    st.caption("Courses popular among students with similar learning paths")

    collab_recommendations = Recommender.get_collaborative_filtering_recommendations(st.session_state.user_id, limit=6)

    if collab_recommendations:
        cols = st.columns(2)
        for idx, course in enumerate(collab_recommendations):
            with cols[idx % 2]:
                st.markdown(render_course_card(course), unsafe_allow_html=True)

                # Show explanation
                explanation = Recommender.get_explanation_for_recommendation(
                    st.session_state.user_id,
                    course['course_id'],
                    'collaborative'
                )
                st.caption(f"💡 {explanation}")

                col_a, col_b = st.columns([1, 1])

                with col_a:
                    if st.button("View Details", key=f"collab_view_{course['course_id']}"):
                        Recommender.track_recommendation_click(st.session_state.user_id, course['course_id'])
                        st.session_state.selected_course = course['course_id']
                        st.switch_page("pages/1_📚_Course_Catalog.py")

                with col_b:
                    from models.course import Course

                    is_enrolled = Course.is_user_enrolled(st.session_state.user_id, course['course_id'])
                    if is_enrolled:
                        st.success("Enrolled ✓")
                    else:
                        if st.button("Enroll", key=f"collab_enroll_{course['course_id']}"):
                            Course.enroll_user(st.session_state.user_id, course['course_id'])
                            st.success("Enrolled!")
                            st.rerun()
    else:
        st.info("Enroll in more courses to get recommendations based on similar learners!")

    st.markdown("---")

