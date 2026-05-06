"""
Complete Installation Verification and Setup Script
Run this after installation to verify everything is working
"""

import sys
import os
import subprocess

def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70 + "\n")

def print_success(text):
    """Print success message"""
    print(f"✅ {text}")

def print_error(text):
    """Print error message"""
    print(f"❌ {text}")

def print_warning(text):
    """Print warning message"""
    print(f"⚠️  {text}")

def print_info(text):
    """Print info message"""
    print(f"ℹ️  {text}")

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print_success(f"Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print_error(f"Python {version.major}.{version.minor}.{version.micro} - Need 3.9+")
        return False

def check_mysql():
    """Check MySQL installation"""
    try:
        result = subprocess.run(['mysql', '--version'], 
                              capture_output=True, 
                              text=True,
                              timeout=5)
        if result.returncode == 0:
            version = result.stdout.strip()
            print_success(f"MySQL installed: {version}")
            return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        print_error("MySQL not found or not responding")
        print_info("Download from: https://dev.mysql.com/downloads/")
        return False
    return False

def check_dependencies():
    """Check if all required packages are installed"""
    required_packages = {
        'streamlit': 'streamlit',
        'mysql-connector-python': 'mysql.connector',
        'pandas': 'pandas',
        'plotly': 'plotly',
        'bcrypt': 'bcrypt',
        'python-dotenv': 'dotenv',
        'scikit-learn': 'sklearn',
        'numpy': 'numpy',
        'Pillow': 'PIL'
    }
    
    all_installed = True
    for package_name, import_name in required_packages.items():
        try:
            __import__(import_name)
            print_success(f"{package_name}")
        except ImportError:
            print_error(f"{package_name} - Not installed")
            all_installed = False
    
    if not all_installed:
        print_warning("Install missing packages: pip install -r requirements.txt")
    
    return all_installed

def check_env_file():
    """Check if .env file exists and is configured"""
    if not os.path.exists('.env'):
        print_error(".env file not found")
        print_info("Create it from template:")
        print_info("  copy .env.example .env")
        print_info("  Then edit with your MySQL credentials")
        return False
    
    print_success(".env file exists")
    
    # Check if it's configured
    with open('.env', 'r') as f:
        content = f.read()
        if 'your_password_here' in content:
            print_warning(".env file contains default password")
            print_info("Please update with your actual MySQL password")
            return False
    
    print_success(".env file appears configured")
    return True

def check_database_connection():
    """Check if database connection works"""
    try:
        from dotenv import load_dotenv
        import mysql.connector
        
        load_dotenv()
        
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', ''),
            database=os.getenv('DB_NAME', 'elearning_db'),
            port=int(os.getenv('DB_PORT', 3306))
        )
        
        cursor = conn.cursor()
        cursor.execute("SELECT DATABASE()")
        db_name = cursor.fetchone()[0]
        
        print_success(f"Connected to database: {db_name}")
        
        # Check if tables exist
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        if len(tables) > 0:
            print_success(f"Found {len(tables)} tables in database")
            
            # Check sample data
            cursor.execute("SELECT COUNT(*) FROM users")
            user_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM courses")
            course_count = cursor.fetchone()[0]
            
            print_info(f"Database contains {user_count} users and {course_count} courses")
            
            if user_count == 0 or course_count == 0:
                print_warning("Database is empty. Load sample data:")
                print_info("  mysql -u root -p course_db< database\\sample_data.sql")
        else:
            print_warning("No tables found. Run schema script:")
            print_info("  mysql -u root -p course_db < database\\schema.sql")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print_error(f"Database connection failed: {str(e)}")
        print_info("Check your .env configuration")
        print_info("Ensure MySQL service is running")
        return False

def check_project_structure():
    """Check if all required files and folders exist"""
    required_items = {
        'files': [
            'app.py',
            'requirements.txt',
            '.env.example',

            'SETUP_GUIDE.md',
            'QUICKSTART.md',
            
            
        ],
        'directories': [
            'database',
            'models',
            'utils',
            'pages'
        ],
        'database_files': [
            'database/schema.sql',
            'database/sample_data.sql',
            'database/db_connection.py'
        ],
        'model_files': [
            'models/user.py',
            'models/course.py',
            'models/quiz.py',
            'models/progress.py'
        ],
        'util_files': [
            'utils/auth.py',
            'utils/helpers.py',
            'utils/recommender.py'
        ],
        'page_files': [
            'pages/1_📚_Course_Catalog.py',
            'pages/2_📊_My_Progress.py',
            'pages/3_🎯_Recommendations.py',
            'pages/4_👤_Profile.py'
        ]
    }
    
    all_exist = True
    
    # Check directories
    for directory in required_items['directories']:
        if os.path.isdir(directory):
            print_success(f"Directory: {directory}/")
        else:
            print_error(f"Missing directory: {directory}/")
            all_exist = False
    
    # Check all files
    all_files = (required_items['files'] + 
                 required_items['database_files'] + 
                 required_items['model_files'] + 
                 required_items['util_files'] + 
                 required_items['page_files'])
    
    for file_path in all_files:
        if os.path.isfile(file_path):
            print_success(f"File: {file_path}")
        else:
            print_error(f"Missing file: {file_path}")
            all_exist = False
    
    return all_exist

def test_import_modules():
    """Test importing project modules"""
    try:
        # Add current directory to path
        sys.path.insert(0, os.getcwd())
        
        print_info("Testing module imports...")
        
        from database.db_connection import DatabaseConnection
        print_success("database.db_connection imported")
        
        from models.user import User
        print_success("models.user imported")
        
        from models.course import Course
        print_success("models.course imported")
        
        from models.quiz import Quiz
        print_success("models.quiz imported")
        
        from models.progress import Progress
        print_success("models.progress imported")
        
        from utils.auth import init_session_state
        print_success("utils.auth imported")
        
        from utils.helpers import format_duration
        print_success("utils.helpers imported")
        
        from utils.recommender import Recommender
        print_success("utils.recommender imported")
        
        return True
        
    except Exception as e:
        print_error(f"Import failed: {str(e)}")
        return False

def run_quick_tests():
    """Run quick functionality tests"""
    try:
        print_info("Running quick tests...")
        
        # Test helper functions
        from utils.helpers import format_duration, get_mood_emoji
        
        duration = format_duration(90)
        assert duration == "1h 30min", "format_duration test failed"
        print_success("Helper functions working")
        
        # Test mood emoji
        emoji = get_mood_emoji('focused')
        assert emoji == '🎯', "get_mood_emoji test failed"
        print_success("Mood system working")
        
        return True
        
    except Exception as e:
        print_error(f"Test failed: {str(e)}")
        return False

def main():
    """Run all verification checks"""
    print("\n" + "🎓 " * 20)
    print("   E-LEARNING PLATFORM - INSTALLATION VERIFICATION")
    print("🎓 " * 20)
    
    results = {}
    
    # Check Python
    print_header("1. Python Version Check")
    results['python'] = check_python_version()
    
    # Check MySQL
    print_header("2. MySQL Installation Check")
    results['mysql'] = check_mysql()
    
    # Check project structure
    print_header("3. Project Structure Check")
    results['structure'] = check_project_structure()
    
    # Check dependencies
    print_header("4. Python Dependencies Check")
    results['dependencies'] = check_dependencies()
    
    # Check .env file
    print_header("5. Environment Configuration Check")
    results['env'] = check_env_file()
    
    # Check database connection
    print_header("6. Database Connection Check")
    results['database'] = check_database_connection()
    
    # Test imports
    print_header("7. Module Import Test")
    results['imports'] = test_import_modules()
    
    # Run quick tests
    print_header("8. Functionality Tests")
    results['tests'] = run_quick_tests()
    
    # Summary
    print_header("📊 VERIFICATION SUMMARY")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for check, status in results.items():
        status_icon = "✅" if status else "❌"
        print(f"{status_icon} {check.title()}")
    
    print(f"\n{'=' * 70}")
    print(f"  Results: {passed}/{total} checks passed")
    print(f"{'=' * 70}\n")
    
    if passed == total:
        print_success("🎉 ALL CHECKS PASSED! 🎉")
        print()
        print("✅ Your installation is complete and ready to use!")
        print()
        print("🚀 To start the application, run:")
        print("   streamlit run app.py")
        print()
        print("📚 Demo Login Credentials:")
        print("   Email: john.doe@email.com")
        print("   Password: password123")
        print()
        print("📖 For more information, see:")
        print("   -  (Full documentation)")
        print("   - QUICKSTART.md (Quick start guide)")
        print("   - (Database reference)")
        print()
    else:
        print_warning("⚠️  SOME CHECKS FAILED")
        print()
        print("Please fix the issues above before running the application.")
        print()
        print("📖 For help, see:")
        print("   - SETUP_GUIDE.md (Detailed setup instructions)")
        print("   - (Troubleshooting section)")
        print()
        
        if not results['dependencies']:
            print("📦 To install dependencies:")
            print("   pip install -r requirements.txt")
            print()
        
        if not results['env']:
            print("⚙️  To configure environment:")
            print("   copy .env.example .env")
            print("   Then edit .env with your MySQL credentials")
            print()
        
        if not results['database']:
            print("🗄️  To set up database:")
            print("   mysql -u root -p course_db < database\\schema.sql")
            print("   mysql -u root -p course_db < database\\sample_data.sql")
            print()
    
    print("=" * 70)
    print()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Verification cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {str(e)}")
        sys.exit(1)
