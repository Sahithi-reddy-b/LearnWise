import streamlit as st
from utils.auth import check_authentication, init_session_state, get_current_user, logout
from models.user import User
from models.course import Course
from models.progress import Progress
from utils.helpers import *

st.set_page_config(page_title="Profile", page_icon="👤", layout="wide")

init_session_state()

if not check_authentication():
    st.warning("Please log in to view your profile.")
    st.stop()

st.title("👤 My Profile")

# Get user data
user = get_current_user()

if not user:
    st.error("User not found.")
    st.stop()

# Profile tabs
tab1, tab2, tab3 = st.tabs(["📋 Profile Info", "⚙️ Settings", "📊 Activity"])

with tab1:
    col1, col2 = st.columns([1, 2])
    
    with col1:
        # Profile picture placeholder
        st.markdown("""
        <div style="width: 150px; height: 150px; border-radius: 50%; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); display: flex; align-items: center; justify-content: center; margin: 20px auto;">
            <h1 style="color: white; font-size: 60px; margin: 0;">{}</h1>
        </div>
        """.format(user['first_name'][0].upper()), unsafe_allow_html=True)
        
        st.markdown(f"<h3 style='text-align: center;'>{user['first_name']} {user['last_name']}</h3>", unsafe_allow_html=True)
        st.markdown(f"<p style='text-align: center; color: #666;'>{user['email']}</p>", unsafe_allow_html=True)
    
    with col2:
        st.markdown("### About Me")
        
        if user['bio']:
            st.markdown(user['bio'])
        else:
            st.caption("No bio added yet.")
        
        st.markdown("---")
        
        st.markdown("### Account Details")
        col_a, col_b = st.columns(2)
        
        with col_a:
            st.markdown(f"**Member Since:** {format_date(user['created_at'])}")
            if user['last_login']:
                st.markdown(f"**Last Login:** {format_date(user['last_login'])}")
        
        with col_b:
            if user['date_of_birth']:
                st.markdown(f"**Date of Birth:** {user['date_of_birth']}")
            st.markdown(f"**Status:** {'✅ Active' if user['is_active'] else '❌ Inactive'}")
    
    st.markdown("---")

    # Learning statistics
    user_stats = User.get_user_stats(st.session_state.user_id)

    if user_stats:
        st.markdown("### 📈 Learning Overview")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Courses Enrolled", user_stats.get('total_courses_enrolled', 0))

        with col2:
            st.metric("Courses Completed", user_stats.get('courses_completed', 0))

        with col3:
            st.metric("Total Lessons", user_stats.get('total_lessons_completed', 0))

        # SAFE parsing for avg quiz score (handles None, strings, etc.)
        avg_raw = user_stats.get('average_quiz_score', None)
        try:
            # if avg_raw is None, this sets avg_score to 0.0
            avg_score = float(avg_raw) if avg_raw is not None else 0.0
        except (TypeError, ValueError):
            avg_score = 0.0

        with col4:
            st.metric("Avg Quiz Score", f"{avg_score:.1f}%")

        # Time spent
        total_time = user_stats.get('total_time_spent_minutes', 0)
        if total_time:
            st.markdown(f"**Total Learning Time:** {format_duration(total_time)}")

    st.markdown("---")
    
    # Recent activity
    st.markdown("### 📚 Recent Activity")
    
    recent_activity = User.get_recent_activity(st.session_state.user_id, limit=5)
    
    if recent_activity:
        for activity in recent_activity:
            col_a, col_b = st.columns([3, 1])
            
            with col_a:
                status_icon = "✅" if activity['completed'] else "📖"
                st.markdown(f"{status_icon} **{activity['lesson_title']}**")
                st.caption(f"{activity['course_title']} • {activity['module_title']}")
            
            with col_b:
                st.caption(format_date(activity['last_accessed']))
                if activity['time_spent']:
                    st.caption(f"⏱️ {format_duration(activity['time_spent'])}")
    else:
        st.info("No recent activity.")

with tab2:
    st.markdown("### ⚙️ Profile Settings")
    
    with st.form("profile_form"):
        st.markdown("#### Edit Profile")
        
        col1, col2 = st.columns(2)
        
        with col1:
            new_first_name = st.text_input("First Name", value=user['first_name'])
        
        with col2:
            new_last_name = st.text_input("Last Name", value=user['last_name'])
        
        new_bio = st.text_area("Bio", value=user['bio'] if user['bio'] else "", height=100)
        
        update_profile = st.form_submit_button("Update Profile", use_container_width=True)
        
        if update_profile:
            if User.update_profile(st.session_state.user_id, new_first_name, new_last_name, new_bio):
                st.success("Profile updated successfully!")
                st.session_state.user_name = f"{new_first_name} {new_last_name}"
                st.rerun()
            else:
                st.error("Failed to update profile.")
    
    st.markdown("---")
    
    # Logout button
    if st.button("🚪 Logout", use_container_width=True, type="secondary"):
        logout()
        st.success("Logged out successfully!")
        st.rerun()

with tab3:
    st.markdown("### 📊 Learning Activity")
    
    # Get enrollments
    enrollments = Course.get_user_enrollments(st.session_state.user_id)
    
    if enrollments:
        st.markdown(f"#### Enrolled Courses ({len(enrollments)})")
        
        for enrollment in enrollments:
            with st.expander(f"{enrollment['title']} - {enrollment['progress_percentage']:.0f}% Complete"):
                st.markdown(f"**Category:** {enrollment['category_name']}")
                st.markdown(f"**Difficulty:** {enrollment['difficulty_level']}")
                st.markdown(f"**Enrolled:** {format_date(enrollment['enrolled_at'])}")
                st.markdown(f"**Status:** {enrollment['status'].title()}")
                
                st.markdown(render_progress_bar(enrollment['progress_percentage']), unsafe_allow_html=True)
                
                if st.button("View Course", key=f"view_{enrollment['course_id']}"):
                    st.session_state.selected_course = enrollment['course_id']
                    st.switch_page("pages/1_📚_Course_Catalog.py")
    
    st.markdown("---")
    
    # Achievements summary
    achievements = Progress.get_achievements(st.session_state.user_id)
    
    st.markdown(f"### 🏆 Achievements ({len(achievements)})")
    
    if achievements:
        cols = st.columns(4)
        for idx, achievement in enumerate(achievements[:4]):
            with cols[idx]:
                st.markdown(f"""
                <div style="text-align: center; padding: 10px;">
                    <h1>{achievement['badge_icon']}</h1>
                    <p style="font-size: 12px; font-weight: bold; margin: 0;">{achievement['achievement_name']}</p>
                    <p style="font-size: 11px; color: #888; margin: 0;">{achievement['points']} pts</p>
                </div>
                """, unsafe_allow_html=True)
        
        if len(achievements) > 4:
            st.caption(f"And {len(achievements) - 4} more achievements...")
        
        if st.button("View All Achievements"):
            st.switch_page("pages/2_📊_My_Progress.py")
    else:
        st.info("No achievements earned yet. Keep learning!")
    
    st.markdown("---")
    
    # Certificates
    certificates = Progress.get_certificates(st.session_state.user_id)
    
    st.markdown(f"### 📜 Certificates ({len(certificates)})")
    
    if certificates:
        for cert in certificates[:3]:
            st.markdown(f"🎓 **{cert['course_title']}**")
            st.caption(f"Code: {cert['certificate_code']} • Issued: {format_date(cert['issued_at'])}")
        
        if len(certificates) > 3:
            st.caption(f"And {len(certificates) - 3} more certificates...")
        
        if st.button("View All Certificates"):
            st.switch_page("pages/2_📊_My_Progress.py")
    else:
        st.info("Complete courses to earn certificates!")
