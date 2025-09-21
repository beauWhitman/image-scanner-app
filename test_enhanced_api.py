#!/usr/bin/env python3
"""
Test the enhanced ML service image scanning API
"""
import requests
import base64
from PIL import Image, ImageDraw
import io

def create_test_image():
    """Create a simple test image with text and shapes"""
    img = Image.new('RGB', (800, 600), color='white')
    draw = ImageDraw.Draw(img)
    
    # Draw some shapes
    draw.rectangle([50, 50, 200, 150], fill='blue', outline='black')
    draw.ellipse([300, 50, 450, 200], fill='red', outline='black')
    draw.polygon([(600, 50), (750, 100), (700, 200), (550, 150)], fill='green', outline='black')
    
    # Add some text
    draw.text((100, 300), "Hello World", fill='black')
    draw.text((100, 350), "Test Image 123", fill='black')
    draw.text((100, 400), "Enhanced ML Analysis", fill='black')
    
    return img

def test_enhanced_scan():
    """Test the enhanced image scanning endpoint"""
    print("🚀 Testing Enhanced Image Scanning API...")
    
    # Create test image
    print("📸 Creating test image...")
    test_image = create_test_image()
    
    # Convert to bytes
    img_buffer = io.BytesIO()
    test_image.save(img_buffer, format='JPEG')
    img_bytes = img_buffer.getvalue()
    
    # Upload to API
    print("📡 Uploading to enhanced scan endpoint...")
    files = {'file': ('test_image.jpg', img_bytes, 'image/jpeg')}
    
    try:
        response = requests.post('http://localhost:8000/scan-image', files=files, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Enhanced scan successful!")
            print(f"   📁 Filename: {result.get('filename')}")
            print(f"   ⏱️  Processing time: {result.get('processing_time_seconds')}s")
            print(f"   🔍 Total detections: {len(result.get('detections', []))}")
            print(f"   🤖 Models used: {', '.join(result.get('models_used', []))}")
            
            # Show detection types
            detections = result.get('detections', [])
            object_detections = [d for d in detections if d.get('type') == 'object']
            text_detections = [d for d in detections if d.get('type') == 'text']
            
            print(f"   🎯 Object detections: {len(object_detections)}")
            for det in object_detections[:3]:  # Show first 3
                print(f"      - {det.get('label')} ({det.get('confidence', 0):.2f})")
            
            print(f"   📝 Text detections: {len(text_detections)}")
            for det in text_detections[:3]:  # Show first 3
                print(f"      - '{det.get('text', '')}' ({det.get('confidence', 0):.2f})")
            
            # Show image analysis
            image_info = result.get('image_info', {})
            scene_analysis = image_info.get('scene_analysis', {})
            classifications = image_info.get('classifications', [])
            
            print(f"   🖼️  Image: {image_info.get('width')}x{image_info.get('height')}")
            print(f"   🎨 Scene type: {scene_analysis.get('scene_type', 'unknown')}")
            if classifications:
                print(f"   🏷️  Top classification: {classifications[0].get('label')} ({classifications[0].get('score', 0):.2f})")
            
            return True
            
        else:
            print(f"❌ Enhanced scan failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Enhanced scan error: {e}")
        return False

if __name__ == "__main__":
    success = test_enhanced_scan()
    if success:
        print("🎉 Enhanced ML API test completed successfully!")
    else:
        print("💥 Enhanced ML API test failed!")
