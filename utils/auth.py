import streamlit as st
from models.user import User

def init_session_state():
    """Initialize session state variables"""
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'user_email' not in st.session_state:
        st.session_state.user_email = None
    if 'user_name' not in st.session_state:
        st.session_state.user_name = None
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False

def login_required(func):
    """Decorator to require authentication for a page"""
    def wrapper(*args, **kwargs):
        init_session_state()
        if not st.session_state.authenticated:
            st.warning("Please log in to access this page.")
            st.stop()
        return func(*args, **kwargs)
    return wrapper

def login(email, password):
    """Authenticate user and set session state"""
    user = User.authenticate(email, password)
    if user:
        st.session_state.user_id = user['user_id']
        st.session_state.user_email = user['email']
        st.session_state.user_name = f"{user['first_name']} {user['last_name']}"
        st.session_state.authenticated = True
        return True
    return False

def logout():
    """Clear session state and logout"""
    st.session_state.user_id = None
    st.session_state.user_email = None
    st.session_state.user_name = None
    st.session_state.authenticated = False

def get_current_user():
    """Get current logged-in user"""
    if st.session_state.authenticated and st.session_state.user_id:
        return User.get_user_by_id(st.session_state.user_id)
    return None

def check_authentication():
    """Check if user is authenticated"""
    init_session_state()
    return st.session_state.authenticated
