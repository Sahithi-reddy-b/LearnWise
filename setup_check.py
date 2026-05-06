"""
Quick setup script to verify environment and provide setup instructions
"""

import sys
import subprocess
import os

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print("❌ Python 3.9 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    return True

def check_mysql():
    """Check if MySQL is accessible"""
    try:
        result = subprocess.run(['mysql', '--version'], 
                              capture_output=True, 
                              text=True)
        if result.returncode == 0:
            print(f"✅ MySQL found: {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        print("❌ MySQL not found in PATH")
        print("   Please install MySQL: https://dev.mysql.com/downloads/")
        return False
    return False

def check_env_file():
    """Check if .env file exists"""
    if os.path.exists('.env'):
        print("✅ .env file found")
        return True
    else:
        print("⚠️  .env file not found")
        print("   Please create .env from .env.example:")
        print("   copy .env.example .env")
        print("   Then edit .env with your MySQL credentials")
        return False

def check_dependencies():
    """Check if required packages are installed"""
    required = ['streamlit', 'mysql-connector-python', 'pandas', 'plotly', 'bcrypt']
    missing = []
    
    for package in required:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package} installed")
        except ImportError:
            missing.append(package)
            print(f"❌ {package} not installed")
    
    if missing:
        print("\n⚠️  Missing packages. Install with:")
        print("   pip install -r requirements.txt")
        return False
    return True

def main():
    """Run all checks"""
    print("=" * 60)
    print("🎓 E-Learning Platform - Setup Verification")
    print("=" * 60)
    print()
    
    checks = []
    
    print("Checking Python version...")
    checks.append(check_python_version())
    print()
    
    print("Checking MySQL installation...")
    checks.append(check_mysql())
    print()
    
    print("Checking environment configuration...")
    checks.append(check_env_file())
    print()
    
    print("Checking Python dependencies...")
    checks.append(check_dependencies())
    print()
    
    print("=" * 60)
    
    if all(checks):
        print("✅ All checks passed!")
        print("\n📋 Next Steps:")
        print("1. Create database:")
        print("   mysql -u root -p course_db < database/schema.sql")
        print("\n2. Load sample data (optional):")
        print("   mysql -u root -p course_db < database/sample_data.sql")
        print("\n3. Run the application:")
        print("   streamlit run app.py")
    else:
        print("⚠️  Some checks failed. Please fix the issues above.")
        print("\n📖 For detailed instructions, see SETUP_GUIDE.md")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
