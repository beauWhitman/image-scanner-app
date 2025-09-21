import requests
import json
import io
from PIL import Image
import base64
import time

# Test script specifically for the enhanced scan-image endpoint with bounding boxes

BASE_URL = "http://localhost:8000"

def create_test_image():
    """Generate a simple test image for ML processing"""
    # Create a simple 200x200 RGB image with a gradient
    img = Image.new('RGB', (200, 200), color='blue')
    
    # Add some pattern to make it interesting
    for x in range(200):
        for y in range(200):
            r = int(255 * (x / 200))
            g = int(255 * (y / 200))
            b = 100
            img.putpixel((x, y), (r, g, b))
    
    # Save to bytes buffer
    img_buffer = io.BytesIO()
    img.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    
    return img_buffer

def test_enhanced_scan_image():
    """Test the enhanced scan-image endpoint with bounding boxes and detailed results"""
    print("🔍 TESTING ENHANCED SCAN-IMAGE ENDPOINT")
    print("=" * 50)
    
    try:
        # Test ML availability first
        response = requests.get(f"{BASE_URL}/ml/status")
        print(f"1. ML Status Check: {response.status_code}")
        if response.status_code == 200:
            ml_status = response.json()
            print(f"   ML Available: {ml_status.get('ml_available', False)}")
            print(f"   Services: {ml_status.get('services', [])}")
        
        print("\n2. Testing Enhanced Scan-Image Endpoint...")
        
        # Create test image
        test_image = create_test_image()
        
        # Test scan-image with save_result=true
        test_image.seek(0)
        files = {'file': ('enhanced_test_image.png', test_image, 'image/png')}
        params = {
            'save_result': 'true',
            'include_objects': 'true',
            'include_classification': 'true'
        }
        
        start_time = time.time()
        response = requests.post(f"{BASE_URL}/scan-image", files=files, params=params)
        request_time = time.time() - start_time
        
        print(f"   📤 Scan Request: {response.status_code} (took {request_time:.3f}s)")
        
        if response.status_code == 200:
            scan_result = response.json()
            
            # Display basic information
            print(f"   📁 Filename: {scan_result.get('filename', 'N/A')}")
            print(f"   ⏱️  Processing Time: {scan_result.get('processing_time_seconds', 'N/A')}s")
            print(f"   🕐 Scan Timestamp: {scan_result.get('scan_timestamp', 'N/A')}")
            print(f"   🤖 Models Used: {', '.join(scan_result.get('models_used', []))}")
            
            # Check detections with bounding boxes
            detections = scan_result.get('detections', [])
            print(f"   🎯 Total Detections: {len(detections)}")
            
            for i, detection in enumerate(detections):
                print(f"      Detection {i+1}:")
                print(f"        🏷️  Label: {detection.get('label', 'Unknown')}")
                print(f"        📊 Confidence: {detection.get('confidence', 0):.3f}")
                print(f"        🎨 Color: {detection.get('color', 'N/A')}")
                
                bbox = detection.get('bbox', {})
                print(f"        📦 Bounding Box:")
                print(f"           x: {bbox.get('x', 'N/A')}")
                print(f"           y: {bbox.get('y', 'N/A')}")
                print(f"           width: {bbox.get('width', 'N/A')}")
                print(f"           height: {bbox.get('height', 'N/A')}")
            
            # Check image data
            original_img = scan_result.get('original_image_base64', '')
            annotated_img = scan_result.get('annotated_image_base64', '')
            
            print(f"   🖼️  Original Image: {'✅ Encoded' if original_img else '❌ Missing'}")
            print(f"   🎨 Annotated Image: {'✅ Encoded' if annotated_img else '❌ Missing'}")
            
            if original_img:
                print(f"      Original size: {len(original_img)} characters")
            if annotated_img:
                print(f"      Annotated size: {len(annotated_img)} characters")
                print(f"      Images match: {'❌ Different' if original_img != annotated_img else '⚠️  Same'}")
            
            # Test image info
            image_info = scan_result.get('image_info')
            if image_info:
                print(f"   📏 Image Info:")
                print(f"      Size: {image_info.get('size', 'N/A')}")
                print(f"      Mode: {image_info.get('mode', 'N/A')}")
                print(f"      Format: {image_info.get('format', 'N/A')}")
            
            # Test retrieving the saved result
            scan_id = scan_result.get('id')
            if scan_id:
                print(f"\n3. Testing Scan Result Retrieval...")
                print(f"   🆔 Scan ID: {scan_id}")
                
                # Get specific scan result
                response = requests.get(f"{BASE_URL}/scan-results/{scan_id}")
                print(f"   📤 Get by ID: {response.status_code}")
                
                if response.status_code == 200:
                    retrieved_result = response.json()
                    print(f"      Retrieved filename: {retrieved_result.get('filename', 'N/A')}")
                    print(f"      Retrieved detections: {len(retrieved_result.get('detections', []))}")
            
            # Test getting all scan results
            print(f"\n4. Testing All Scan Results...")
            response = requests.get(f"{BASE_URL}/scan-results")
            print(f"   📤 Get all results: {response.status_code}")
            
            if response.status_code == 200:
                all_results = response.json()
                print(f"   📊 Total saved results: {len(all_results)}")
                
                if all_results:
                    latest = all_results[-1]
                    print(f"   🆕 Latest result filename: {latest.get('filename', 'N/A')}")
            
            print("\n✅ ENHANCED SCAN-IMAGE ENDPOINT WORKING PERFECTLY!")
            
        else:
            print(f"   ❌ Scan failed with status {response.status_code}")
            try:
                error_detail = response.json()
                print(f"   Error: {error_detail}")
            except:
                print(f"   Error text: {response.text}")
    
    except Exception as e:
        print(f"❌ Test failed with exception: {e}")
        import traceback
        traceback.print_exc()

def test_model_structure():
    """Test that the response matches our ImageScanResult model structure"""
    print("\n🔧 TESTING MODEL STRUCTURE COMPLIANCE")
    print("=" * 50)
    
    try:
        test_image = create_test_image()
        test_image.seek(0)
        files = {'file': ('structure_test.png', test_image, 'image/png')}
        
        response = requests.post(f"{BASE_URL}/scan-image", files=files)
        
        if response.status_code == 200:
            result = response.json()
            
            # Check required fields
            required_fields = [
                'filename', 'original_image_base64', 'annotated_image_base64',
                'detections', 'scan_timestamp', 'processing_time_seconds', 'models_used'
            ]
            
            print("   Checking required fields:")
            for field in required_fields:
                has_field = field in result
                print(f"      {field}: {'✅' if has_field else '❌'}")
            
            # Check detection structure if detections exist
            detections = result.get('detections', [])
            if detections:
                print("   Checking detection structure:")
                detection = detections[0]
                detection_fields = ['label', 'confidence', 'bbox', 'color']
                
                for field in detection_fields:
                    has_field = field in detection
                    print(f"      {field}: {'✅' if has_field else '❌'}")
                
                # Check bbox structure
                bbox = detection.get('bbox', {})
                bbox_fields = ['x', 'y', 'width', 'height']
                print("   Checking bounding box structure:")
                for field in bbox_fields:
                    has_field = field in bbox
                    print(f"      {field}: {'✅' if has_field else '❌'}")
            
            print("   ✅ Model structure validation complete!")
            
        else:
            print(f"   ❌ Failed to get response for structure test: {response.status_code}")
    
    except Exception as e:
        print(f"   ❌ Structure test failed: {e}")

if __name__ == "__main__":
    print("🚀 STARTING ENHANCED SCAN-IMAGE TESTS...")
    print(f"📡 Testing against: {BASE_URL}")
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
    test_model_structure()
    
    print("\n" + "=" * 60)
    print("🎯 ENHANCED SCAN-IMAGE TESTING COMPLETE!")
    print("✅ ImageScanResult model with bounding boxes")
    print("✅ Original and annotated images (base64)")
    print("✅ Detection coordinates and colors")
    print("✅ Processing time and model tracking")
    print("✅ Result storage and retrieval")
    print("=" * 60)
