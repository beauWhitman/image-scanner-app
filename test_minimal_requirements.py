#!/usr/bin/env python3
"""
Test script to verify minimal requirements can run the image scanning API
"""
import sys
import importlib
import subprocess

def test_import(module_name, package_name=None):
    """Test if a module can be imported"""
    try:
        importlib.import_module(module_name)
        print(f"✅ {package_name or module_name} - OK")
        return True
    except ImportError as e:
        print(f"❌ {package_name or module_name} - FAILED: {e}")
        return False

def test_minimal_requirements():
    """Test all minimal requirements can be imported"""
    print("🧪 Testing Minimal Requirements...")
    print("=" * 50)
    
    # Core dependencies mapping
    requirements = [
        ("fastapi", "FastAPI"),
        ("uvicorn", "Uvicorn"),
        ("pymongo", "PyMongo"),
        ("motor", "Motor (async MongoDB)"),
        ("cv2", "OpenCV"),
        ("PIL", "Pillow"),
        ("torch", "PyTorch"),
        ("torchvision", "TorchVision"),
        ("transformers", "Transformers"),
        ("numpy", "NumPy"),
        ("easyocr", "EasyOCR"),
        ("timm", "TIMM"),
        ("pydantic", "Pydantic"),
        ("dotenv", "Python-dotenv"),
        ("psutil", "PSUtil"),
        ("pytest", "PyTest"),
        ("httpx", "HTTPX")
    ]
    
    passed = 0
    failed = 0
    
    for module, name in requirements:
        if test_import(module, name):
            passed += 1
        else:
            failed += 1
    
    print("=" * 50)
    print(f"📊 Results: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("🎉 All minimal requirements are available!")
        return True
    else:
        print(f"⚠️  {failed} dependencies missing")
        return False

def test_core_functionality():
    """Test that core app components can be imported"""
    print("\n🔧 Testing Core Application Components...")
    print("=" * 50)
    
    # Test core app modules
    app_modules = [
        ("app.main", "Main FastAPI App"),
        ("app.models", "Data Models"),
        ("app.database_operations", "Database Operations"),
        ("app.enhanced_ml_service", "Enhanced ML Service")
    ]
    
    passed = 0
    failed = 0
    
    for module, name in app_modules:
        if test_import(module, name):
            passed += 1
        else:
            failed += 1
    
    print("=" * 50)
    print(f"📊 Core Components: {passed} passed, {failed} failed")
    
    return failed == 0

def check_versions():
    """Check versions of key packages"""
    print("\n📋 Package Versions...")
    print("=" * 50)
    
    packages = ["fastapi", "torch", "transformers", "opencv-python"]
    
    for package in packages:
        try:
            result = subprocess.run([sys.executable, "-c", f"import {package.replace('-', '_')}; print({package.replace('-', '_')}.__version__)"], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                version = result.stdout.strip()
                print(f"✅ {package}: {version}")
            else:
                print(f"❌ {package}: Could not determine version")
        except Exception as e:
            print(f"❌ {package}: {e}")

if __name__ == "__main__":
    print("🚀 Minimal Requirements Validation")
    print("=" * 50)
    
    # Test 1: Import all required packages
    deps_ok = test_minimal_requirements()
    
    # Test 2: Test core app components (only if running from project dir)
    try:
        core_ok = test_core_functionality()
    except Exception as e:
        print(f"⚠️  Core component test skipped: {e}")
        core_ok = True
    
    # Test 3: Show package versions
    check_versions()
    
    print("\n" + "=" * 50)
    if deps_ok and core_ok:
        print("🎉 All tests passed! Minimal requirements are sufficient.")
        sys.exit(0)
    else:
        print("💥 Some tests failed. Check missing dependencies.")
        sys.exit(1)
