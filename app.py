import streamlit as st
from utils.auth import init_session_state, login, logout, check_authentication
from models.user import User
from models.course import Course
from utils.recommender import Recommender
from utils.helpers import *
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="LearnWise - E-Learning Platform",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS
def load_css():
    st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #45a049;
    }
    .course-card {
        border: 1px solid #ddd;
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
        background: white;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    h1, h2, h3 {
        color: #2c3e50;
    }
    </style>
    """, unsafe_allow_html=True)

load_css()
init_session_state()

# Sidebar
with st.sidebar:
    st.markdown("---")

    if check_authentication():
        st.success(f"👋 Welcome, {st.session_state.user_name}!")
        if st.button("🚪 Logout", use_container_width=True):
            logout()
            st.rerun()
    else:
        st.info("Please log in to access all features")

# ================= LOGIN / REGISTER =================
if not check_authentication():
    st.title("🎓 Welcome to LearnWise")
    st.subheader("Your Personalized Learning Journey Starts Here")

    tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])

    with tab1:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Login")

            if submit:
                if login(email, password):
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Invalid credentials")

    with tab2:
        with st.form("register_form"):
            col1, col2 = st.columns(2)
            with col1:
                first_name = st.text_input("First Name")
            with col2:
                last_name = st.text_input("Last Name")

            reg_email = st.text_input("Email")
            reg_password = st.text_input("Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            dob = st.date_input("Date of Birth", min_value=datetime(1950, 1, 1))
            bio = st.text_area("Bio")

            submit = st.form_submit_button("Create Account")

            if submit:
                if reg_password != confirm_password:
                    st.error("Passwords do not match")
                else:
                    User.create_user(reg_email, reg_password, first_name, last_name, dob, bio)
                    st.success("Account created! Please login.")

# ================= DASHBOARD =================
else:
    st.title("🎓 Your Learning Dashboard")



    st.markdown("---")

    dashboard_data = Recommender.get_personalized_dashboard(st.session_state.user_id)
    user_stats = User.get_user_stats(st.session_state.user_id)

    # ================= STATS =================
    st.markdown("### 📊 Your Learning Stats")
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        total_courses = user_stats.get('total_courses_enrolled', 0) if user_stats else 0
        st.markdown(f"""
        <div class="metric-card">
            <h3>{total_courses}</h3>
            <p>Courses Enrolled</p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        completed = user_stats.get('courses_completed', 0) if user_stats else 0
        st.markdown(f"""
        <div class="metric-card" style="background:linear-gradient(135deg,#f093fb,#f5576c);">
            <h3>{completed}</h3>
            <p>Courses Completed</p>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        lessons = user_stats.get('total_lessons_completed', 0) if user_stats else 0
        st.markdown(f"""
        <div class="metric-card" style="background:linear-gradient(135deg,#4facfe,#00f2fe);">
            <h3>{lessons}</h3>
            <p>Lessons Completed</p>
        </div>
        """, unsafe_allow_html=True)

    # ✅ FIXED PART
    with c4:
        avg_score = user_stats.get('average_quiz_score') if user_stats else 0
        avg_score = 0.0 if avg_score is None else float(avg_score)

        st.markdown(f"""
        <div class="metric-card" style="background:linear-gradient(135deg,#fa709a,#fee140);">
            <h3>{avg_score:.1f}%</h3>
            <p>Avg Quiz Score</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Continue Learning
    if dashboard_data.get('continue_learning'):
        st.markdown("### 📚 Continue Learning")
        for course in dashboard_data['continue_learning'][:3]:
            st.markdown(render_course_card(course), unsafe_allow_html=True)

    # Recommendations
    if dashboard_data.get('popular'):
        st.markdown("### 🔥 Popular Courses")
        cols = st.columns(4)
        for col, course in zip(cols, dashboard_data['popular'][:4]):
            with col:
                st.markdown(course['title'])
                st.caption(truncate_text(course['description'], 60))
