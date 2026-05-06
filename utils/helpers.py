import streamlit as st
from datetime import datetime, timedelta


def format_duration(minutes):
    """Format duration in minutes to human-readable string"""
    if minutes < 60:
        return f"{minutes} min"
    hours = minutes // 60
    mins = minutes % 60
    if mins == 0:
        return f"{hours}h"
    return f"{hours}h {mins}min"


def format_date(date_obj):
    """Format date object to readable string"""
    if isinstance(date_obj, str):
        try:
            date_obj = datetime.strptime(date_obj, '%Y-%m-%d %H:%M:%S')
        except:
            return date_obj

    if not date_obj:
        return "N/A"

    now = datetime.now()
    diff = now - date_obj

    if diff.days == 0:
        if diff.seconds < 3600:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    elif diff.days == 1:
        return "Yesterday"
    elif diff.days < 7:
        return f"{diff.days} days ago"
    else:
        return date_obj.strftime('%b %d, %Y')


def get_difficulty_color(difficulty):
    """Get color code for difficulty level"""
    colors = {
        'Beginner': '#28a745',
        'Intermediate': '#ffc107',
        'Advanced': '#dc3545'
    }
    return colors.get(difficulty, '#6c757d')


def get_mood_emoji(mood):
    """Get emoji for mood state"""
    emojis = {
        'motivated': '💪',
        'curious': '🤔',
        'stressed': '😰',
        'focused': '🎯',
        'relaxed': '😌',
        'energetic': '⚡',
        'tired': '😴'
    }
    return emojis.get(mood, '😊')


def get_mood_description(mood):
    """Get description for mood state"""
    descriptions = {
        'motivated': 'Ready to take on challenges',
        'curious': 'Eager to explore new topics',
        'stressed': 'Need something calming',
        'focused': 'Ready for deep work',
        'relaxed': 'In a learning mood',
        'energetic': 'Full of energy',
        'tired': 'Need something light'
    }
    return descriptions.get(mood, 'Ready to learn')


def render_progress_bar(percentage, height=10):
    """Render a custom progress bar"""
    percentage = min(100, max(0, percentage))
    color = '#28a745' if percentage >= 75 else '#ffc107' if percentage >= 50 else '#dc3545' if percentage >= 25 else '#6c757d'

    return f"""
    <div style="background-color: #e9ecef; border-radius: 10px; height: {height}px; overflow: hidden;">
        <div style="background-color: {color}; width: {percentage}%; height: 100%; border-radius: 10px; transition: width 0.3s ease;"></div>
    </div>
    """


def render_star_rating(rating, max_rating=5):
    """Render star rating"""
    full_stars = int(rating)
    half_star = rating - full_stars >= 0.5
    empty_stars = max_rating - full_stars - (1 if half_star else 0)

    stars = '⭐' * full_stars
    if half_star:
        stars += '✨'
    stars += '☆' * empty_stars

    return f"{stars} {rating:.1f}"


def render_course_card(course, show_enroll=True):
    """Render a course card with consistent styling"""
    progress = course.get('progress_percentage', 0)
    description = course.get('description', '')
    truncated_description = description[:120] + '...' if len(description) > 120 else description

    card_html = f"""
    <div style="
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
        background: white;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        transition: transform 0.2s, box-shadow 0.2s;
        cursor: pointer;
        min-height: 240px;
        height: 240px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    " onmouseover="this.style.transform='translateY(-5px)'; this.style.boxShadow='0 4px 8px rgba(0,0,0,0.2)'"
       onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 2px 4px rgba(0,0,0,0.1)'">
        <div>
            <h4 style="margin: 0 0 10px 0; color: #1f1f1f; height: 50px; overflow: hidden; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical;">{course.get('title', 'Course Title')}</h4>
            <p style="color: #666; font-size: 14px; margin: 5px 0; height: 65px; overflow: hidden; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical;">{truncated_description}</p>
        </div>
        <div>
            <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 10px;">
                <span style="color: {get_difficulty_color(course.get('difficulty_level', 'Beginner'))}; font-weight: bold; font-size: 14px;">
                    {course.get('difficulty_level', 'Beginner')}
                </span>
                <span style="color: #888; font-size: 13px;">
                    ⏱️ {format_duration(course.get('estimated_duration', 0) * 60)}
                </span>
            </div>
            <div style="margin-top: 10px;">
                {render_star_rating(course.get('rating', 0))}
            </div>
        </div>
    </div>
    """
    return card_html


def show_success_message(message, duration=3):
    """Show success message with auto-dismiss"""
    st.success(message)


def show_error_message(message):
    """Show error message"""
    st.error(message)


def show_info_message(message):
    """Show info message"""
    st.info(message)


def truncate_text(text, max_length=100):
    """Truncate text to specified length"""
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def calculate_reading_time(text):
    """Calculate estimated reading time for text"""
    words = len(text.split())
    minutes = max(1, words // 200)  # Average reading speed: 200 words/min
    return minutes


def get_completion_message(percentage):
    """Get motivational message based on completion percentage"""
    if percentage >= 100:
        return "🎉 Congratulations! You've completed this course!"
    elif percentage >= 75:
        return "🔥 Almost there! Keep up the great work!"
    elif percentage >= 50:
        return "💪 You're halfway through! Keep going!"
    elif percentage >= 25:
        return "🚀 Great start! You're making progress!"
    else:
        return "🌟 Begin your learning journey!"