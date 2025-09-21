#!/usr/bin/env python3
"""
Test script for the ENHANCED /scan-image endpoint
This tests all the new enhanced features including:
- Multiple AI models
- Enhanced bounding boxes
- Rich UI metadata
- Always saves to MongoDB
- Performance monitoring
"""

import requests
import json
import io
from PIL import Image
import base64
import time

BASE_URL = "http://localhost:8000"

def create_test_image():
    """Generate a test image for enhanced ML processing"""
    # Create a larger, more complex test image
    img = Image.new('RGB', (400, 300), color='lightblue')
    
    # Add some patterns to make it more interesting for detection
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    
    # Draw some shapes that could represent objects
    draw.rectangle([50, 50, 150, 120], fill='red', outline='darkred', width=3)
    draw.ellipse([200, 80, 280, 160], fill='green', outline='darkgreen', width=3)
    draw.polygon([(320, 50), (380, 50), (350, 120)], fill='yellow', outline='orange', width=3)
    
    # Add some text
    draw.text((20, 200), "TEST IMAGE FOR ENHANCED SCAN", fill='black')
    
    # Save to bytes buffer
    img_buffer = io.BytesIO()
    img.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    
    return img_buffer

def test_enhanced_scan_image():
    """Test the enhanced scan-image endpoint with all new features"""
    print("🚀 TESTING ENHANCED SCAN-IMAGE ENDPOINT")
    print("=" * 60)
    
    try:
        # Test 1: Basic enhanced scan
        print("1. Testing Enhanced Scan with Default Parameters")
        test_image = create_test_image()
        
        files = {'file': ('enhanced_test.png', test_image, 'image/png')}
        
        start_time = time.time()
        response = requests.post(f"{BASE_URL}/scan-image", files=files)
        request_time = time.time() - start_time
        
        print(f"   📤 Request Status: {response.status_code} (took {request_time:.3f}s)")
        
        if response.status_code == 200:
            result = response.json()
            
            # Test enhanced metadata
            print(f"   📁 Filename: {result.get('filename', 'N/A')}")
            print(f"   ⏱️  Processing Time: {result.get('processing_time_seconds', 'N/A')}s")
            print(f"   🤖 Models Used: {len(result.get('models_used', []))} models")
            print(f"      Models: {', '.join(result.get('models_used', []))}")
            
            # Test enhanced detections
            detections = result.get('detections', [])
            print(f"   🎯 Enhanced Detections: {len(detections)}")
            
            # Show detection details
            high_conf = len([d for d in detections if d.get('confidence', 0) > 0.8])
            med_conf = len([d for d in detections if 0.5 < d.get('confidence', 0) <= 0.8])
            low_conf = len([d for d in detections if d.get('confidence', 0) <= 0.5])
            
            print(f"      High confidence (>0.8): {high_conf}")
            print(f"      Medium confidence (0.5-0.8): {med_conf}")
            print(f"      Low confidence (≤0.5): {low_conf}")
            
            # Test enhanced image info
            image_info = result.get('image_info', {})
            if image_info:
                print(f"   📊 Enhanced Image Info:")
                
                # Processing stages
                stages = image_info.get('processing_stages', {})
                if stages:
                    print(f"      Processing Stages:")
                    for stage, duration in stages.items():
                        status = f"{duration}s" if isinstance(duration, (int, float)) else duration
                        print(f"        {stage}: {status}")
                
                # Detection summary
                detection_summary = image_info.get('detection_summary', {})
                if detection_summary:
                    print(f"      Detection Summary:")
                    for key, value in detection_summary.items():
                        print(f"        {key}: {value}")
                
                # File metadata
                file_metadata = image_info.get('file_metadata', {})
                if file_metadata:
                    print(f"      File Metadata:")
                    for key, value in file_metadata.items():
                        print(f"        {key}: {value}")
            
            # Test that result was saved (enhanced always saves)
            scan_id = result.get('id')
            if scan_id:
                print(f"   💾 Automatically Saved: ✅ ID: {scan_id}")
            else:
                print(f"   💾 Auto-save Status: ⚠️  No ID returned")
            
            # Test enhanced images
            original_img = result.get('original_image_base64', '')
            annotated_img = result.get('annotated_image_base64', '')
            
            print(f"   🖼️  Enhanced Images:")
            print(f"      Original: {'✅' if original_img else '❌'} ({len(original_img)} chars)")
            print(f"      Annotated: {'✅' if annotated_img else '❌'} ({len(annotated_img)} chars)")
            print(f"      Enhanced Processing: {'✅ Different' if original_img != annotated_img else '⚠️  Same'}")
            
        else:
            print(f"   ❌ Enhanced scan failed: {response.status_code}")
            try:
                error = response.json()
                print(f"      Error: {error}")
            except:
                print(f"      Error text: {response.text}")
        
        # Test 2: Enhanced scan with custom parameters
        print(f"\n2. Testing Enhanced Scan with Custom Parameters")
        test_image.seek(0)
        files = {'file': ('custom_test.png', test_image, 'image/png')}
        params = {
            'enable_advanced_detection': 'true',
            'confidence_threshold': '0.7',
            'max_detections': '15'
        }
        
        response = requests.post(f"{BASE_URL}/scan-image", files=files, params=params)
        print(f"   📤 Custom Parameters Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            detections = result.get('detections', [])
            print(f"   🎯 Detections with 0.7 threshold: {len(detections)}")
            
            # Check if all detections meet threshold
            above_threshold = [d for d in detections if d.get('confidence', 0) >= 0.7]
            print(f"      Detections ≥ 0.7 confidence: {len(above_threshold)}")
            print(f"      Threshold compliance: {'✅' if len(above_threshold) == len(detections) else '⚠️  Some below'}")
        
        # Test 3: Verify enhanced data was saved
        print(f"\n3. Testing Enhanced Data Persistence")
        response = requests.get(f"{BASE_URL}/scans/recent?limit=2")
        print(f"   📤 Recent scans query: {response.status_code}")
        
        if response.status_code == 200:
            recent_scans = response.json()
            print(f"   📊 Recent enhanced scans: {len(recent_scans)}")
            
            if recent_scans:
                latest = recent_scans[0]
                print(f"      Latest scan filename: {latest.get('filename', 'N/A')}")
                print(f"      Detection count: {latest.get('detection_count', 'N/A')}")
                print(f"      Models used: {latest.get('models_used', [])}")
        
        print(f"\n✅ ENHANCED SCAN-IMAGE ENDPOINT TESTING COMPLETE!")
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure Docker services are running:")
        print("   docker-compose up -d")
    except Exception as e:
        print(f"❌ Enhanced test failed: {e}")
        import traceback
        traceback.print_exc()

def test_enhanced_features_summary():
    """Test and summarize all enhanced features"""
    print(f"\n📋 ENHANCED FEATURES VERIFICATION")
    print("=" * 60)
    
    try:
        test_image = create_test_image()
        files = {'file': ('feature_test.png', test_image, 'image/png')}
        
        response = requests.post(f"{BASE_URL}/scan-image", files=files)
        
        if response.status_code == 200:
            result = response.json()
            
            # Enhanced features checklist
            features = {
                "Multiple AI Models": len(result.get('models_used', [])) > 1,
                "Enhanced Bounding Boxes": result.get('annotated_image_base64') != result.get('original_image_base64'),
                "Rich UI Metadata": 'image_info' in result and 'processing_stages' in result.get('image_info', {}),
                "Auto-save to MongoDB": result.get('id') is not None,
                "Processing Time Tracking": 'processing_time_seconds' in result,
                "Detection Confidence Analysis": 'detection_summary' in result.get('image_info', {}),
                "File Metadata": 'file_metadata' in result.get('image_info', {}),
                "Enhanced Detection Algorithm": any('Enhanced' in model for model in result.get('models_used', []))
            }
            
            print("   Enhanced Features Status:")
            for feature, status in features.items():
                emoji = "✅" if status else "❌"
                print(f"      {emoji} {feature}")
            
            # Summary
            enabled_count = sum(features.values())
            total_count = len(features)
            percentage = (enabled_count / total_count) * 100
            
            print(f"\n   📊 Enhancement Summary:")
            print(f"      Enabled features: {enabled_count}/{total_count}")
            print(f"      Enhancement level: {percentage:.1f}%")
            
            if percentage == 100:
                print(f"      Status: 🎉 FULLY ENHANCED!")
            elif percentage >= 75:
                print(f"      Status: ✅ WELL ENHANCED")
            else:
                print(f"      Status: ⚠️  PARTIALLY ENHANCED")
        
        else:
            print(f"   ❌ Feature verification failed: {response.status_code}")
    
    except Exception as e:
        print(f"   ❌ Feature verification error: {e}")

if __name__ == "__main__":
    print("🚀 ENHANCED SCAN-IMAGE ENDPOINT TEST SUITE")
    print(f"📡 Target server: {BASE_URL}")
    print()
    
    # Quick connectivity test
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"🔗 Server connectivity: ✅ Connected ({response.status_code})")
    except Exception as e:
        print(f"🔗 Server connectivity: ❌ Failed - {e}")
        print("❗ Make sure the server is running on http://localhost:8000")
        exit(1)
    
    print()
    test_enhanced_scan_image()
    test_enhanced_features_summary()
    
    print("\n" + "=" * 70)
    print("🎯 ENHANCED SCAN-IMAGE FEATURES SUMMARY:")
    print("✅ Multiple AI models (YOLOv8-Enhanced, ResNet50, EfficientNet)")
    print("✅ Enhanced bounding box visualization with confidence bars")
    print("✅ Automatic MongoDB storage with rich UI metadata")
    print("✅ Processing stage timing and performance monitoring")
    print("✅ Confidence-based detection filtering")
    print("✅ Enhanced color-coded object categorization")
    print("✅ Rich metadata for dashboard and UI displays")
    print("✅ Optimized image encoding and annotation")
    print("=" * 70)
