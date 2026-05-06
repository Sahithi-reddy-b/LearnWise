# ⚡ Quick Start Guide - Get Running in 5 Minutes!

## 🎯 Prerequisites Checklist
- [ ] Python 3.9+ installed
- [ ] MySQL 8.0+ installed and running
- [ ] MySQL root password ready
- [ ] Git (optional, for cloning)

## 🚀 5-Minute Setup

### Step 1: Verify Environment (30 seconds)
```powershell
# Check Python version
python --version

# Check MySQL
mysql --version

# Run setup checker
python setup_check.py
```

### Step 2: Install Python Packages (1 minute)
```powershell
# Install all dependencies
pip install -r requirements.txt
```

### Step 3: Configure Database (30 seconds)
```powershell
# Copy environment template
copy .env.example .env

# Edit .env with your MySQL password (use notepad or any editor)
notepad .env
```

**Update this line in .env:**
```
DB_PASSWORD=your_actual_mysql_password
```

### Step 4: Create Database (2 minutes)
```powershell
# Create database and load schema
mysql -u root -p -e "CREATE DATABASE elearning_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# Load schema (enter password when prompted)
mysql -u root -p elearning_db < database\schema.sql

# Load sample data (optional but recommended for testing)
mysql -u root -p elearning_db < database\sample_data.sql
```

### Step 5: Launch Application (1 minute)
```powershell
streamlit run app.py
```

The app will open automatically in your browser at `http://localhost:8501`

## 🎉 You're Done!

### Login with Demo Account
- **Email**: `john.doe@email.com`
- **Password**: `password123`

## 🧪 Test the Features

1. **Login** with demo account
2. **Select a mood** (try "Focused" or "Curious")
3. **Browse courses** in Course Catalog
4. **Enroll in a course** (Python for Beginners recommended)
5. **Complete a lesson** and mark it complete
6. **Take a quiz** to see the assessment system
7. **Check progress** in My Progress page
8. **View recommendations** based on your activity

## 🛠️ Troubleshooting

### Problem: MySQL connection error
**Solution:**
```powershell
# Verify MySQL is running
net start | findstr MySQL

# If not running, start it
net start MySQL80

# Test connection
mysql -u root -p -e "SELECT 1;"
```

### Problem: Module not found errors
**Solution:**
```powershell
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Or install specific missing package
pip install streamlit mysql-connector-python pandas plotly bcrypt
```

### Problem: Port 8501 already in use
**Solution:**
```powershell
# Use different port
streamlit run app.py --server.port 8502
```

### Problem: Database already exists error
**Solution:**
```powershell
# Drop and recreate
mysql -u root -p -e "DROP DATABASE IF EXISTS elearning_db; CREATE DATABASE elearning_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# Then reload schema and data
mysql -u root -p elearning_db < database\schema.sql
mysql -u root -p elearning_db < database\sample_data.sql
```

## 📋 Essential Commands Cheat Sheet

### Database Commands
```powershell
# Backup database
mysqldump -u root -p elearning_db > backup.sql

# Restore database
mysql -u root -p elearning_db < backup.sql

# Check database exists
mysql -u root -p -e "SHOW DATABASES LIKE 'elearning_db';"

# View tables
mysql -u root -p elearning_db -e "SHOW TABLES;"
```

### Application Commands
```powershell
# Run app
streamlit run app.py

# Run on different port
streamlit run app.py --server.port 8502

# Clear Streamlit cache
streamlit cache clear

# View Streamlit config
streamlit config show
```

### Python Virtual Environment (Optional but Recommended)
```powershell
# Create virtual environment
python -m venv venv

# Activate
.\venv\Scripts\Activate

# Deactivate
deactivate

# Install packages in venv
pip install -r requirements.txt
```

## 📊 Database Quick Check

Verify your database is set up correctly:
```sql
-- Connect to MySQL
mysql -u root -p elearning_db

-- Run these checks
SELECT COUNT(*) as user_count FROM users;
SELECT COUNT(*) as course_count FROM courses;
SELECT COUNT(*) as category_count FROM categories;

-- Should see:
-- user_count: 5
-- course_count: 20
-- category_count: 8
```

## 🎨 Customize Your Platform

### Change Platform Name
Edit `app.py` line 11:
```python
page_title="Your Platform Name",
```

### Add Your Logo
Replace the placeholder image URL in `app.py` line 62:
```python
st.image("your-logo-url.png", use_container_width=True)
```

### Modify Colors
Edit the CSS in `app.py` starting at line 19:
```css
.stButton>button {
    background-color: #4CAF50;  /* Change this color */
}
```

## 📚 Learning Path Recommendations

### For Testing All Features:
1. **Day 1**: Login, browse courses, enroll in 2-3 courses
2. **Day 2**: Complete lessons, take quizzes
3. **Day 3**: Check progress, view recommendations
4. **Day 4**: Try different moods, explore all pages
5. **Day 5**: Complete a course to get a certificate

### For Demonstration:
1. Show mood-based recommendations
2. Demonstrate course enrollment and progress
3. Take a quiz and show results
4. Display progress charts and statistics
5. Show achievements and certificates

## 🔗 Important Files Reference

| File | Purpose |
|------|---------|
| `app.py` | Main application entry point |
| `.env` | Database configuration (DO NOT commit to Git!) |
| `requirements.txt` | Python dependencies |
| `database/schema.sql` | Database structure |
| `database/sample_data.sql` | Test data |
| `README.md` | Full project documentation |
| `SETUP_GUIDE.md` | Detailed installation guide |
| `SQL_COMMANDS.md` | SQL reference for database operations |

## 💡 Pro Tips

1. **Use sample data** for initial testing - it's already set up with realistic scenarios
2. **Try different moods** to see how recommendations change
3. **Complete at least one course** to see the full workflow including certificates
4. **Check the progress charts** after a few days of activity
5. **Review SQL_COMMANDS.md** to understand database queries

## 🎯 Next Steps

After getting it running:
1. ✅ Explore all features with demo account
2. ✅ Create your own user account
3. ✅ Add custom courses (see SQL_COMMANDS.md)
4. ✅ Customize colors and branding
5. ✅ Review the code to understand architecture
6. ✅ Read PROJECT_SUMMARY.md for technical details

## 📞 Need Help?

1. Check `SETUP_GUIDE.md` for detailed instructions
2. Review `SQL_COMMANDS.md` for database queries
3. See `README.md` for feature documentation
4. Run `python setup_check.py` to verify setup

## 🎓 Ready to Present?

**Demo Script:**
1. Show login page → "Secure authentication with bcrypt"
2. Select mood → "AI-powered mood-based recommendations"
3. Browse courses → "20+ courses across 8 categories"
4. Enroll and start learning → "Real-time progress tracking"
5. Take a quiz → "Interactive assessment system"
6. Check progress page → "Analytics with Plotly charts"
7. View profile → "Achievement system and certificates"

**Key Talking Points:**
- Intelligent recommendation system (mood + history)
- Comprehensive progress tracking with triggers
- Professional UI/UX with Streamlit
- Secure authentication and session management
- Scalable database design with 22 tables
- Production-ready code quality

---

**Estimated Total Setup Time**: 5-7 minutes
**First Launch**: Automatic browser opening
**Demo Account**: Ready to use immediately

🚀 Happy Learning! Now go build something amazing! 🎓
