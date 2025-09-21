#!/usr/bin/env python3
"""
Test runner script for the Contact & ML API
"""
import subprocess
import sys
import os

def run_tests():
    """Run the test suite"""
    print("🧪 Running Contact & ML API Test Suite")
    print("=" * 50)
    
    # Change to project directory
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    
    try:
        # Run pytest with various options
        cmd = [
            "python", "-m", "pytest",
            "-v",                    # Verbose output
            "--tb=short",           # Short traceback format
            "--cov=app",            # Coverage for app directory
            "--cov-report=term",    # Terminal coverage report
            "tests/"                # Test directory
        ]
        
        result = subprocess.run(cmd, capture_output=False)
        
        if result.returncode == 0:
            print("\n✅ All tests passed!")
            return True
        else:
            print("\n❌ Some tests failed!")
            return False
            
    except FileNotFoundError:
        print("❌ pytest not found. Please install test dependencies:")
        print("pip install -r requirements-dev.txt")
        return False
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        return False

def run_specific_tests():
    """Run specific test categories"""
    test_categories = {
        "api": "tests/test_api.py",
        "ml": "tests/test_ml.py", 
        "async": "tests/test_async.py"
    }
    
    print("Available test categories:")
    for name, path in test_categories.items():
        print(f"  - {name}: {path}")
    
    category = input("\nEnter category to test (or 'all'): ").strip().lower()
    
    if category == "all":
        return run_tests()
    elif category in test_categories:
        cmd = ["python", "-m", "pytest", "-v", test_categories[category]]
        result = subprocess.run(cmd)
        return result.returncode == 0
    else:
        print(f"❌ Invalid category: {category}")
        return False

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "select":
        success = run_specific_tests()
    else:
        success = run_tests()
    
    sys.exit(0 if success else 1)
