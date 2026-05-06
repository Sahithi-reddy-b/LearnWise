# E-Learning Platform Setup Guide

## Quick Start Guide

### Prerequisites
- Python 3.9 or higher
- MySQL Server 8.0 or higher
- pip (Python package manager)

### Step-by-Step Installation

#### 1. Install MySQL Server
Download and install MySQL from: https://dev.mysql.com/downloads/mysql/

During installation:
- Set a root password (remember this!)
- Note the port (default: 3306)

#### 2. Create the Database

Open MySQL Command Line Client or MySQL Workbench and run:

```sql
CREATE DATABASE elearning_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

#### 3. Set Up Python Environment

Open PowerShell/Command Prompt in the project directory:

```powershell
# Navigate to project directory
cd C:\elearning_platform

# Create virtual environment (optional but recommended)
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate

# Install dependencies
pip install -r requirements.txt
```

#### 4. Configure Environment Variables

Copy the example environment file:
```powershell
copy .env.example .env
```

Edit `.env` file with your MySQL credentials:
```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password_here
DB_NAME=elearning_db
DB_PORT=3306
```

#### 5. Initialize the Database

Run the schema creation script:
```powershell
mysql -u root -p elearning_db < database\schema.sql
```

Enter your MySQL password when prompted.

#### 6. Load Sample Data (Optional)

Load the sample data to test the platform:
```powershell
mysql -u root -p elearning_db < database\sample_data.sql
```

#### 7. Run the Application

```powershell
streamlit run app.py
```

The application will open in your default browser at `http://localhost:8501`

### Default Login Credentials

After loading sample data, you can login with:
- **Email**: john.doe@email.com
- **Password**: password123

### Troubleshooting

#### MySQL Connection Error
- Verify MySQL service is running
- Check credentials in `.env` file
- Ensure database exists: `SHOW DATABASES;` in MySQL

#### Module Import Errors
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.9+)

#### Port Already in Use
If port 8501 is in use:
```powershell
streamlit run app.py --server.port 8502
```

## Project Structure

```
elearning_platform/
├── app.py                          # Main application entry point
├── requirements.txt                # Python dependencies
├── .env                           # Environment configuration (create from .env.example)
├── README.md                      # Project documentation
├── SETUP_GUIDE.md                 # This file
│
├── database/
│   ├── schema.sql                # Database schema with tables, triggers, views
│   ├── sample_data.sql           # Sample data for testing
│   └── db_connection.py          # Database connection handler
│
├── models/
│   ├── user.py                   # User authentication and profile
│   ├── course.py                 # Course management
│   ├── quiz.py                   # Quiz and assessment
│   └── progress.py               # Progress tracking and achievements
│
├── utils/
│   ├── recommender.py            # Recommendation engine (mood & history based)
│   ├── auth.py                   # Authentication utilities
│   └── helpers.py                # Helper functions and UI components
│
└── pages/
    ├── 1_📚_Course_Catalog.py    # Course browsing and enrollment
    ├── 2_📊_My_Progress.py       # Progress tracking and statistics
    ├── 3_🎯_Recommendations.py   # Personalized recommendations and quizzes
    └── 4_👤_Profile.py           # User profile and settings
```

## Features Overview

### 1. Intelligent Recommendations
- **Mood-Based**: Courses suggested based on your current mood
- **History-Based**: Recommendations from your viewing history
- **Popularity**: Trending courses you might like

### 2. Progress Tracking
- Real-time course completion percentage
- Module and lesson tracking
- Time spent analytics
- Daily learning statistics with charts

### 3. Interactive Quizzes
- Multiple choice questions
- Instant feedback and scoring
- Pass/fail with detailed results
- Retry functionality

### 4. Achievement System
- Earn achievements for milestones
- Collect points and badges
- Track your learning journey

### 5. Certificates
- Automatic certificate generation on course completion
- Unique certificate codes
- Professional certificate design

## Database Schema Highlights

### Main Tables
- **users**: User accounts and profiles
- **courses**: Course information and metadata
- **modules**: Course modules (chapters)
- **lessons**: Individual lessons within modules
- **quizzes**: Assessments with questions
- **enrollments**: User course enrollments
- **lesson_progress**: Track lesson completion
- **quiz_attempts**: Quiz results and scores
- **user_moods**: Mood tracking for recommendations
- **recommendations**: Generated recommendations
- **achievements**: Available achievements
- **certificates**: Issued certificates

### Key Features
- Automatic progress calculation using triggers
- Course rating updates via triggers
- Optimized indexes for performance
- Views for common queries

## Customization

### Adding New Courses
1. Use MySQL Workbench or command line
2. Insert into `courses`, `modules`, `lessons`, and `quizzes` tables
3. Add tags in `course_tags`
4. Map moods in `course_moods` for recommendations

### Modifying UI Colors
Edit the CSS in `app.py`:
```python
def load_css():
    st.markdown("""
    <style>
    /* Customize colors here */
    </style>
    """, unsafe_allow_html=True)
```

### Adding New Achievements
Insert into `achievements` table with criteria.

## Production Deployment

### Security Considerations
1. Change all default passwords
2. Use strong password hashing (already implemented with bcrypt)
3. Enable HTTPS
4. Set secure environment variables
5. Restrict database access
6. Regular backups

### Performance Optimization
1. Enable MySQL query caching
2. Add more indexes for large datasets
3. Use connection pooling
4. Implement caching for recommendations
5. Optimize images and assets

## Support

For issues or questions:
1. Check the README.md
2. Review database logs
3. Check Streamlit logs in terminal
4. Verify MySQL connection

## License

This project is for educational purposes.

---
Happy Learning! 🎓
