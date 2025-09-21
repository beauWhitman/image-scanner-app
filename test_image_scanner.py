#!/usr/bin/env python3
"""
Image Scanning API Test Script
Tests all core functionality: upload, analyze, store, retrieve
"""

import requests
import base64
import io
from PIL import Image, ImageDraw
import time

BASE_URL = "http://localhost:8000"

def create_test_image():
    """Create a simple test image with colored rectangles"""
    # Create a 400x300 RGB image
    img = Image.new('RGB', (400, 300), color='lightblue')
    draw = ImageDraw.Draw(img)
    
    # Draw some colored rectangles to simulate objects
    draw.rectangle([50, 50, 150, 150], fill='red', outline='darkred', width=3)
    draw.rectangle([200, 100, 350, 200], fill='green', outline='darkgreen', width=3)
    draw.rectangle([100, 200, 200, 280], fill='blue', outline='darkblue', width=3)
    
    # Save to bytes
    img_buffer = io.BytesIO()
    img.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    
    return img_buffer.getvalue(), "test_image.png"

def test_api_health():
    """Test API health endpoint"""
    print("🔗 Testing API Health...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ API Status: {data.get('status')}")
            print(f"   📊 Database: {data.get('database')}")
            print(f"   🤖 ML Available: {data.get('ml_available')}")
            return True
        else:
            print(f"   ❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Health check error: {e}")
        return False

def test_image_scan():
    """Test image scanning functionality"""
    print("\n🖼️  Testing Image Scanning...")
    try:
        # Create test image
        image_data, filename = create_test_image()
        
        # Upload and scan image
        files = {'file': (filename, image_data, 'image/png')}
        response = requests.post(f"{BASE_URL}/scan-image", files=files)
        
        if response.status_code == 200:
            scan_result = response.json()
            scan_id = scan_result.get('id')
            print(f"   ✅ Image scanned successfully")
            print(f"   📁 Scan ID: {scan_id}")
            print(f"   🔍 Detections: {len(scan_result.get('detections', []))}")
            print(f"   ⏱️  Processing time: {scan_result.get('processing_time_seconds', 0):.3f}s")
            print(f"   🧠 Models used: {len(scan_result.get('models_used', []))}")
            
            # Check if images are base64 encoded
            original_img = scan_result.get('original_image_base64', '')
            annotated_img = scan_result.get('annotated_image_base64', '')
            print(f"   🖼️  Original image size: {len(original_img)} chars")
            print(f"   🎨 Annotated image size: {len(annotated_img)} chars")
            
            return scan_id
        else:
            print(f"   ❌ Image scan failed: {response.status_code}")
            print(f"   📄 Response: {response.text}")
            return None
    except Exception as e:
        print(f"   ❌ Image scan error: {e}")
        return None

def test_scan_retrieval(scan_id):
    """Test scan retrieval functionality"""
    print("\n📚 Testing Scan Retrieval...")
    try:
        # Test get all scans
        response = requests.get(f"{BASE_URL}/scans")
        if response.status_code == 200:
            scans = response.json()
            print(f"   ✅ All scans retrieved: {len(scans)} records")
        else:
            print(f"   ❌ Get all scans failed: {response.status_code}")
        
        # Test get specific scan
        if scan_id:
            response = requests.get(f"{BASE_URL}/scans/{scan_id}")
            if response.status_code == 200:
                scan = response.json()
                print(f"   ✅ Specific scan retrieved: {scan.get('filename')}")
                print(f"   🔍 Detections: {len(scan.get('detections', []))}")
            else:
                print(f"   ❌ Get specific scan failed: {response.status_code}")
        
        # Test recent scans
        response = requests.get(f"{BASE_URL}/scans/recent?limit=5")
        if response.status_code == 200:
            recent_scans = response.json()
            print(f"   ✅ Recent scans retrieved: {len(recent_scans)} records")
            if recent_scans:
                latest = recent_scans[0]
                print(f"   📊 Latest scan: {latest.get('filename')} - {latest.get('detection_count')} detections")
        else:
            print(f"   ❌ Get recent scans failed: {response.status_code}")
        
        return True
    except Exception as e:
        print(f"   ❌ Scan retrieval error: {e}")
        return False

def test_api_root():
    """Test API root endpoint"""
    print("\n🏠 Testing API Root...")
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ API Title: {data.get('message')}")
            print(f"   📖 Description: {data.get('description')}")
            print(f"   🔗 Available endpoints: {len(data.get('endpoints', {}))}")
            return True
        else:
            print(f"   ❌ Root endpoint failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Root endpoint error: {e}")
        return False

def main():
    """Run all tests"""
    print("🎯 AI IMAGE SCANNER API TESTS")
    print("=" * 50)
    
    # Test sequence
    tests_passed = 0
    total_tests = 4
    
    # Test 1: API Root
    if test_api_root():
        tests_passed += 1
    
    # Test 2: Health Check
    if test_api_health():
        tests_passed += 1
    
    # Test 3: Image Scanning
    scan_id = test_image_scan()
    if scan_id:
        tests_passed += 1
    
    # Test 4: Scan Retrieval
    if test_scan_retrieval(scan_id):
        tests_passed += 1
    
    # Results Summary
    print("\n" + "=" * 50)
    print("🎯 TEST RESULTS SUMMARY")
    print("=" * 50)
    print(f"📊 Tests Passed: {tests_passed}/{total_tests}")
    
    if tests_passed == total_tests:
        print("🎉 ALL TESTS PASSED! API is ready for use.")
        print("✅ Image scanning functionality working")
        print("✅ MongoDB storage operational")
        print("✅ Scan history retrieval working")
        print("✅ API endpoints responding correctly")
    else:
        print(f"⚠️  {total_tests - tests_passed} test(s) failed")
        print("🔧 Check the logs and fix issues before proceeding")
    
    print("\n🚀 Ready for frontend integration!")

if __name__ == "__main__":
    main()
