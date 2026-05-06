import streamlit as st
from utils.auth import check_authentication, init_session_state
from models.course import Course
from models.progress import Progress
from models.quiz import Quiz
from utils.helpers import *
import plotly.graph_objects as go
from datetime import datetime, timedelta

st.set_page_config(page_title="My Progress", page_icon="📊", layout="wide")

init_session_state()

if not check_authentication():
    st.warning("Please log in to view your progress.")
    st.stop()

st.title("📊 My Learning Progress")

# Get user enrollments
enrollments = Course.get_user_enrollments(st.session_state.user_id)

# Overview metrics
col1, col2, col3, col4 = st.columns(4)

active_courses = [e for e in enrollments if e['status'] == 'active']
completed_courses = [e for e in enrollments if e['status'] == 'completed']

with col1:
    st.metric("📚 Total Courses", len(enrollments))

with col2:
    st.metric("✅ Completed", len(completed_courses))

with col3:
    st.metric("📖 In Progress", len(active_courses))

with col4:
    avg_progress = sum(e['progress_percentage'] for e in active_courses) / len(active_courses) if active_courses else 0
    st.metric("📈 Avg Progress", f"{avg_progress:.1f}%")

st.markdown("---")

# Tabs for different views
tab1, tab2, tab3 = st.tabs(["📚 Courses", "📈 Statistics", "📜 Certificates"])

with tab1:
    if not enrollments:
        st.info("You haven't enrolled in any courses yet. Visit the Course Catalog to get started!")
    else:
        # Filter
        status_filter = st.selectbox("Filter by status", ["All", "Active", "Completed"])
        
        filtered = enrollments
        if status_filter != "All":
            filtered = [e for e in enrollments if e['status'].lower() == status_filter.lower()]
        
        # Display courses
        for enrollment in filtered:
            with st.expander(f"**{enrollment['title']}** - {enrollment['category_name']}", expanded=True):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"*{enrollment['description'][:150]}...*")
                    st.markdown(render_progress_bar(enrollment['progress_percentage'], height=20), unsafe_allow_html=True)
                    st.caption(f"Progress: {enrollment['progress_percentage']:.1f}% • Enrolled: {format_date(enrollment['enrolled_at'])}")
                    
                    # Get detailed progress
                    detailed_progress = Progress.get_course_progress_detailed(st.session_state.user_id, enrollment['course_id'])
                    
                    if detailed_progress:
                        st.markdown("**Module Progress:**")
                        for module in detailed_progress:
                            col_a, col_b, col_c = st.columns([2, 1, 1])
                            with col_a:
                                st.caption(f"Module {module['module_number']}: {module['module_title']}")
                            with col_b:
                                st.caption(f"{module['completed_lessons']}/{module['total_lessons']} lessons")
                            with col_c:
                                module_progress = (module['completed_lessons'] / module['total_lessons'] * 100) if module['total_lessons'] > 0 else 0
                                st.caption(f"{module_progress:.0f}%")
                
                with col2:
                    if st.button("Continue Learning", key=f"continue_{enrollment['course_id']}", use_container_width=True):
                        st.session_state.selected_course = enrollment['course_id']
                        st.switch_page("pages/1_📚_Course_Catalog.py")
                    
                    if enrollment['progress_percentage'] >= 100 and enrollment['status'] == 'completed':
                        st.success("🎉 Completed!")
                    else:
                        st.info(get_completion_message(enrollment['progress_percentage']))

with tab2:
    st.markdown("### 📈 Learning Statistics")

    # Get daily stats
    daily_stats = Progress.get_user_daily_stats(st.session_state.user_id, days=14)

    if daily_stats:
        # Time spent chart
        dates = [stat['stat_date'].strftime('%m/%d') for stat in reversed(daily_stats)]
        time_spent = [stat['total_time_spent'] for stat in reversed(daily_stats)]

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=dates,
            y=time_spent,
            name='Time Spent (minutes)',
            marker_color='rgb(55, 83, 109)'
        ))

        fig.update_layout(
            title='Daily Learning Time (Last 14 Days)',
            xaxis_title='Date',
            yaxis_title='Minutes',
            height=400
        )

        st.plotly_chart(fig, use_container_width=True)

        # Lessons and quizzes chart
        lessons = [stat['lessons_completed'] for stat in reversed(daily_stats)]
        quizzes = [stat['quizzes_taken'] for stat in reversed(daily_stats)]
        
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=dates, y=lessons, mode='lines+markers', name='Lessons Completed'))
        fig2.add_trace(go.Scatter(x=dates, y=quizzes, mode='lines+markers', name='Quizzes Taken'))
        
        fig2.update_layout(
            title='Daily Activity',
            xaxis_title='Date',
            yaxis_title='Count',
            height=400
        )
        
        st.plotly_chart(fig2, use_container_width=True)
        
        # Summary stats
        col1, col2, col3 = st.columns(3)
        
        total_time = sum(stat['total_time_spent'] for stat in daily_stats)
        total_lessons = sum(stat['lessons_completed'] for stat in daily_stats)
        total_quizzes = sum(stat['quizzes_taken'] for stat in daily_stats)
        
        with col1:
            st.metric("Total Time (14 days)", format_duration(total_time))
        with col2:
            st.metric("Lessons Completed", total_lessons)
        with col3:
            st.metric("Quizzes Taken", total_quizzes)
    else:
        st.info("Start learning to see your statistics!")
    
    # Quiz Performance
    st.markdown("### 🎯 Quiz Performance")
    
    quiz_attempts = Quiz.get_user_attempts(st.session_state.user_id)
    
    if quiz_attempts:
        passed = len([a for a in quiz_attempts if a['passed']])
        total = len(quiz_attempts)
        avg_score = sum(a['score'] for a in quiz_attempts) / total
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Attempts", total)
        with col2:
            st.metric("Passed", f"{passed}/{total}")
        with col3:
            st.metric("Average Score", f"{avg_score:.1f}%")
        
        # Recent attempts
        st.markdown("**Recent Quiz Attempts:**")
        for attempt in quiz_attempts[:5]:
            col_a, col_b, col_c = st.columns([2, 1, 1])
            
            with col_a:
                st.markdown(f"**{attempt['quiz_title']}**")
                st.caption(f"{attempt['course_title']}")
            
            with col_b:
                st.markdown(f"Score: **{attempt['score']:.1f}%**")
                st.caption("✅ Passed" if attempt['passed'] else "❌ Failed")
            
            with col_c:
                st.caption(format_date(attempt['attempted_at']))
    else:
        st.info("No quiz attempts yet.")

with tab3:
    st.markdown("### 📜 Your Certificates")
    
    certificates = Progress.get_certificates(st.session_state.user_id)
    
    if certificates:
        for cert in certificates:
            st.markdown(f"""
            <div style="border: 3px solid #4CAF50; border-radius: 15px; padding: 30px; margin: 20px 0; background: linear-gradient(135deg, #E8F5E9 0%, #C8E6C9 100%);">
                <h2 style="color: #2E7D32; text-align: center;">🎓 Certificate of Completion</h2>
                <h3 style="text-align: center; color: #1B5E20;">{cert['course_title']}</h3>
                <p style="text-align: center; color: #4CAF50;">Instructor: {cert['instructor_name']}</p>
                <p style="text-align: center; color: #666; margin-top: 20px;">Certificate Code: <strong>{cert['certificate_code']}</strong></p>
                <p style="text-align: center; color: #666;">Issued: {format_date(cert['issued_at'])}</p>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("Complete courses to earn certificates!")
