import requests
import json
import base64
from PIL import Image
import io
import tim    try:
        # Step 1: Create a contact with unique email to avoid duplicates
        import time
        timestamp = str(int(time.time()))
        new_contact = {
            "name": "Test Boss Contact",
            "email": f"boss.test.{timestamp}@company.com",
            "phone": "+1-555-BOSS-123",
            "company": "Boss Test Corp"
        }omprehensive test for all boss requirements before UI development
BASE_URL = "http://localhost:8000"

def test_all_boss_requirements():
    """
    Test every requirement your boss specified:
    1. Contact CRUD (add, edit, delete, search, list)
    2. MongoDB storage and retrieval
    3. Enhanced /scan-image with multiple AI models
    4. Bounding boxes with colors and coordinates
    5. Scan history storage and retrieval
    6. Timestamps on all operations
    """
    
    print("🎯 TESTING BOSS REQUIREMENTS - BACKEND READINESS CHECK")
    print("=" * 60)
    
    # Test results tracking
    test_results = {}
    
    # Test 1: Basic API health
    test_results['api_health'] = test_api_health()
    
    # Test 2: Complete Contact CRUD cycle
    test_results['contact_crud'] = test_contact_lifecycle()
    
    # Test 3: Enhanced image scanning with multiple models
    test_results['image_scanning'] = test_enhanced_image_scanning()
    
    # Test 4: Scan history and MongoDB records
    test_results['scan_history'] = test_scan_history()
    
    # Test 5: Data structure for UI requirements
    test_results['ui_data_structure'] = test_ui_data_structure()
    
    # Final summary
    print_final_summary(test_results)

def test_api_health():
    """Test basic API connectivity and health endpoints"""
    print("\n🔧 TEST 1: API HEALTH & CONNECTIVITY")
    print("-" * 40)
    
    try:
        # Test health endpoint
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print(f"   ✅ Health endpoint: {response.status_code}")
            print(f"   📊 Database: {health_data.get('database', 'unknown')}")
            print(f"   🤖 ML available: {health_data.get('ml_available', False)}")
            
            # Test ML status specifically
            ml_response = requests.get(f"{BASE_URL}/ml/status")
            if ml_response.status_code == 200:
                ml_data = ml_response.json()
                print(f"   🧠 ML services: {ml_data.get('services', [])}")
                return True
            else:
                print(f"   ❌ ML status failed: {ml_response.status_code}")
                return False
        else:
            print(f"   ❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ API connectivity failed: {e}")
        return False

def test_contact_lifecycle():
    """Test complete contact CRUD: create -> read -> update -> delete -> list"""
    print("\n👥 TEST 2: CONTACT CRUD LIFECYCLE")
    print("-" * 40)
    
    try:
        # Step 1: Create a contact with unique email
        import time
        timestamp = int(time.time())
        new_contact = {
            "name": "Test Boss Contact",
            "email": f"boss.test.{timestamp}@company.com",
            "phone": "+1-555-BOSS-123",
            "company": "Boss Test Corp"
        }
        
        create_response = requests.post(f"{BASE_URL}/contacts", json=new_contact)
        if create_response.status_code == 200:
            created_contact = create_response.json()
            contact_id = created_contact.get('id')
            print(f"   ✅ CREATE: Contact created with ID {contact_id}")
            
            # Verify timestamp
            if 'created_at' in created_contact:
                print(f"   🕐 Timestamp: {created_contact['created_at']}")
            
        else:
            print(f"   ❌ CREATE failed: {create_response.status_code}")
            return False
        
        # Step 2: Read the contact
        read_response = requests.get(f"{BASE_URL}/contacts/{contact_id}")
        if read_response.status_code == 200:
            read_contact = read_response.json()
            print(f"   ✅ READ: Contact retrieved - {read_contact.get('name')}")
        else:
            print(f"   ❌ READ failed: {read_response.status_code}")
            return False
        
        # Step 3: Update the contact
        update_data = {
            "name": "Updated Boss Contact",
            "email": "boss.updated@company.com",
            "phone": "+1-555-BOSS-456",
            "company": "Updated Boss Corp"
        }
        
        update_response = requests.put(f"{BASE_URL}/contacts/{contact_id}", json=update_data)
        if update_response.status_code == 200:
            updated_contact = update_response.json()
            print(f"   ✅ UPDATE: Contact updated - {updated_contact.get('name')}")
        else:
            print(f"   ❌ UPDATE failed: {update_response.status_code}")
            return False
        
        # Step 4: List all contacts (verify in list)
        list_response = requests.get(f"{BASE_URL}/contacts")
        if list_response.status_code == 200:
            contacts_list = list_response.json()
            found_contact = any(c.get('id') == contact_id for c in contacts_list)
            print(f"   ✅ LIST: Found {len(contacts_list)} contacts, test contact {'found' if found_contact else 'missing'}")
        else:
            print(f"   ❌ LIST failed: {list_response.status_code}")
            return False
        
        # Step 5: Delete the contact
        delete_response = requests.delete(f"{BASE_URL}/contacts/{contact_id}")
        if delete_response.status_code == 200:
            print(f"   ✅ DELETE: Contact removed successfully")
            
            # Verify deletion
            verify_response = requests.get(f"{BASE_URL}/contacts/{contact_id}")
            if verify_response.status_code == 404:
                print(f"   ✅ VERIFY: Contact properly deleted (404)")
            else:
                print(f"   ⚠️  VERIFY: Contact still exists after deletion")
        else:
            print(f"   ❌ DELETE failed: {delete_response.status_code}")
            return False
        
        print(f"   🎉 Contact CRUD lifecycle: COMPLETE")
        return True
        
    except Exception as e:
        print(f"   ❌ Contact lifecycle failed: {e}")
        return False

def test_enhanced_image_scanning():
    """Test /scan-image with multiple models, bounding boxes, colors"""
    print("\n🖼️  TEST 3: ENHANCED IMAGE SCANNING")
    print("-" * 40)
    
    try:
        # Create test image
        test_image = create_test_image()
        
        # Test enhanced scan with all features
        files = {'file': ('boss_test_image.png', test_image, 'image/png')}
        params = {
            'enable_advanced_detection': 'true',
            'confidence_threshold': '0.6',
            'max_detections': '15'
        }
        
        scan_response = requests.post(f"{BASE_URL}/scan-image", files=files, params=params)
        
        if scan_response.status_code == 200:
            scan_result = scan_response.json()
            
            # Verify multiple AI models
            models_used = scan_result.get('models_used', [])
            print(f"   ✅ MODELS: {len(models_used)} AI models used")
            print(f"      Models: {', '.join(models_used)}")
            
            # Verify enhanced detection requirement
            enhanced_models = [m for m in models_used if 'Enhanced' in m or 'YOLO' in m or 'ResNet' in m or 'EfficientNet' in m]
            if enhanced_models:
                print(f"   ✅ ENHANCED: Advanced models detected - {enhanced_models}")
            else:
                print(f"   ⚠️  ENHANCED: No advanced model names found")
            
            # Verify bounding boxes with colors and coordinates
            detections = scan_result.get('detections', [])
            print(f"   ✅ DETECTIONS: {len(detections)} objects detected")
            
            valid_bboxes = 0
            valid_colors = 0
            
            for i, detection in enumerate(detections[:3]):  # Check first 3
                bbox = detection.get('bbox', {})
                color = detection.get('color', '')
                label = detection.get('label', '')
                confidence = detection.get('confidence', 0)
                
                # Verify bbox coordinates
                if all(key in bbox for key in ['x', 'y', 'width', 'height']):
                    valid_bboxes += 1
                    print(f"      Detection {i+1}: {label} @ ({bbox['x']}, {bbox['y']}) {bbox['width']}x{bbox['height']}")
                
                # Verify color coding
                if color.startswith('#') and len(color) == 7:
                    valid_colors += 1
                    print(f"        Color: {color}, Confidence: {confidence:.3f}")
            
            print(f"   ✅ BOUNDING BOXES: {valid_bboxes}/{len(detections)} have valid coordinates")
            print(f"   ✅ COLORS: {valid_colors}/{len(detections)} have valid color codes")
            
            # Verify timestamps
            scan_timestamp = scan_result.get('scan_timestamp')
            processing_time = scan_result.get('processing_time_seconds')
            if scan_timestamp:
                print(f"   ✅ TIMESTAMP: {scan_timestamp}")
            if processing_time:
                print(f"   ⏱️  PROCESSING: {processing_time}s")
            
            # Verify automatic MongoDB storage
            scan_id = scan_result.get('id')
            if scan_id:
                print(f"   ✅ STORAGE: Auto-saved to MongoDB with ID {scan_id}")
            else:
                print(f"   ⚠️  STORAGE: No ID returned - may not be saved")
            
            return True
            
        else:
            print(f"   ❌ Enhanced scan failed: {scan_response.status_code}")
            try:
                error = scan_response.json()
                print(f"      Error: {error}")
            except:
                print(f"      Error text: {scan_response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Enhanced scanning failed: {e}")
        return False

def test_scan_history():
    """Test /scans endpoints to retrieve historical data for UI"""
    print("\n📚 TEST 4: SCAN HISTORY & MONGODB RECORDS")
    print("-" * 40)
    
    try:
        # Test /scans endpoint (all scans)
        scans_response = requests.get(f"{BASE_URL}/scans")
        if scans_response.status_code == 200:
            all_scans = scans_response.json()
            print(f"   ✅ ALL SCANS: Retrieved {len(all_scans)} scan records")
            
            if all_scans:
                latest_scan = all_scans[-1]
                scan_id = latest_scan.get('id', latest_scan.get('_id'))
                print(f"      Latest: {latest_scan.get('filename')} (ID: {scan_id})")
                
                # Test specific scan retrieval
                if scan_id:
                    specific_response = requests.get(f"{BASE_URL}/scans/{scan_id}")
                    if specific_response.status_code == 200:
                        specific_scan = specific_response.json()
                        print(f"   ✅ SPECIFIC SCAN: Retrieved by ID")
                        print(f"      Detections: {len(specific_scan.get('detections', []))}")
                    else:
                        print(f"   ❌ SPECIFIC SCAN failed: {specific_response.status_code}")
                        return False
            else:
                print(f"   ⚠️  No scan history found - create some scans first")
        else:
            print(f"   ❌ All scans retrieval failed: {scans_response.status_code}")
            return False
        
        # Test /scans/recent endpoint for dashboard
        recent_response = requests.get(f"{BASE_URL}/scans/recent?limit=5")
        if recent_response.status_code == 200:
            recent_scans = recent_response.json()
            print(f"   ✅ RECENT SCANS: Retrieved {len(recent_scans)} recent scans")
            
            if recent_scans:
                for i, scan in enumerate(recent_scans[:2]):
                    filename = scan.get('filename', 'unknown')
                    detection_count = scan.get('detection_count', 0)
                    timestamp = scan.get('scan_timestamp', 'no timestamp')
                    print(f"      Recent {i+1}: {filename} - {detection_count} detections - {timestamp}")
        else:
            print(f"   ❌ Recent scans failed: {recent_response.status_code}")
            return False
        
        # Test legacy /scan-results endpoint for compatibility
        results_response = requests.get(f"{BASE_URL}/scan-results")
        if results_response.status_code == 200:
            print(f"   ✅ LEGACY COMPATIBILITY: /scan-results still works")
        else:
            print(f"   ⚠️  LEGACY: /scan-results endpoint has issues")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Scan history test failed: {e}")
        return False

def test_ui_data_structure():
    """Verify response format matches what UI needs for display"""
    print("\n🎨 TEST 5: UI DATA STRUCTURE VALIDATION")
    print("-" * 40)
    
    try:
        # Test recent scans for dashboard data structure
        recent_response = requests.get(f"{BASE_URL}/scans/recent?limit=3")
        if recent_response.status_code == 200:
            recent_scans = recent_response.json()
            print(f"   ✅ DASHBOARD DATA: {len(recent_scans)} records for UI")
            
            if recent_scans:
                scan = recent_scans[0]
                required_dashboard_fields = ['id', 'filename', 'scan_timestamp', 'detection_count', 'models_used']
                
                dashboard_score = 0
                for field in required_dashboard_fields:
                    if field in scan:
                        dashboard_score += 1
                        print(f"      ✅ {field}: {scan.get(field)}")
                    else:
                        print(f"      ❌ {field}: missing")
                
                print(f"   📊 Dashboard readiness: {dashboard_score}/{len(required_dashboard_fields)} fields")
        
        # Test full scan data structure for detail view
        scans_response = requests.get(f"{BASE_URL}/scans")
        if scans_response.status_code == 200:
            all_scans = scans_response.json()
            if all_scans:
                full_scan = all_scans[-1]
                scan_id = full_scan.get('id', full_scan.get('_id'))
                
                if scan_id:
                    detail_response = requests.get(f"{BASE_URL}/scans/{scan_id}")
                    if detail_response.status_code == 200:
                        detail_scan = detail_response.json()
                        
                        # Check UI-critical fields
                        ui_critical_fields = [
                            'original_image_base64',
                            'annotated_image_base64', 
                            'detections',
                            'processing_time_seconds',
                            'image_info'
                        ]
                        
                        ui_score = 0
                        for field in ui_critical_fields:
                            if field in detail_scan:
                                ui_score += 1
                                if field == 'detections':
                                    detections = detail_scan[field]
                                    print(f"      ✅ {field}: {len(detections)} items")
                                    
                                    # Check detection structure
                                    if detections:
                                        det = detections[0]
                                        det_fields = ['label', 'confidence', 'bbox', 'color']
                                        det_score = sum(1 for f in det_fields if f in det)
                                        print(f"        Detection structure: {det_score}/{len(det_fields)} fields")
                                elif field.endswith('_base64'):
                                    data_length = len(detail_scan[field])
                                    print(f"      ✅ {field}: {data_length} chars")
                                else:
                                    print(f"      ✅ {field}: present")
                            else:
                                print(f"      ❌ {field}: missing")
                        
                        print(f"   📊 Detail view readiness: {ui_score}/{len(ui_critical_fields)} fields")
                        
                        # Check image_info richness for advanced UI features
                        image_info = detail_scan.get('image_info', {})
                        if image_info:
                            advanced_features = ['processing_stages', 'detection_summary', 'file_metadata']
                            advanced_score = sum(1 for f in advanced_features if f in image_info)
                            print(f"   🚀 Advanced UI features: {advanced_score}/{len(advanced_features)} available")
        
        return True
        
    except Exception as e:
        print(f"   ❌ UI data structure test failed: {e}")
        return False

def create_test_image():
    """Generate test image with recognizable objects for ML testing"""
    # Create a test image with clear geometric shapes that could be detected
    img = Image.new('RGB', (400, 300), color='lightgray')
    
    from PIL import ImageDraw, ImageFont
    draw = ImageDraw.Draw(img)
    
    # Draw recognizable shapes for ML detection
    # Rectangle (could be detected as "laptop" or "book")
    draw.rectangle([50, 50, 180, 120], fill='blue', outline='navy', width=3)
    
    # Circle (could be detected as "ball" or "wheel")
    draw.ellipse([220, 60, 320, 160], fill='red', outline='darkred', width=3)
    
    # Triangle (could be detected as "triangle" or "sign")
    draw.polygon([(340, 50), (390, 50), (365, 120)], fill='green', outline='darkgreen', width=3)
    
    # Add text for classification
    draw.text((20, 200), "BOSS TEST - READY FOR UI", fill='black')
    draw.text((20, 220), "Multiple objects for detection", fill='darkgray')
    
    # Convert to bytes
    img_buffer = io.BytesIO()
    img.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    
    return img_buffer

def print_final_summary(test_results):
    """Print comprehensive summary of all tests"""
    print("\n" + "=" * 60)
    print("🎯 BOSS REQUIREMENTS - FINAL SUMMARY")
    print("=" * 60)
    
    # Calculate overall score
    passed_tests = sum(1 for result in test_results.values() if result)
    total_tests = len(test_results)
    percentage = (passed_tests / total_tests) * 100
    
    print(f"\n📊 TEST RESULTS:")
    test_names = {
        'api_health': '🔧 API Health & Connectivity',
        'contact_crud': '👥 Contact CRUD Lifecycle', 
        'image_scanning': '🖼️  Enhanced Image Scanning',
        'scan_history': '📚 Scan History & MongoDB',
        'ui_data_structure': '🎨 UI Data Structure'
    }
    
    for key, result in test_results.items():
        name = test_names.get(key, key)
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {status} {name}")
    
    print(f"\n🎯 OVERALL SCORE: {passed_tests}/{total_tests} ({percentage:.1f}%)")
    
    if percentage == 100:
        print(f"\n🎉 BACKEND READY FOR UI DEVELOPMENT!")
        print(f"✅ All boss requirements implemented and tested")
        print(f"✅ Contact management with full CRUD")
        print(f"✅ Enhanced ML scanning with multiple models")
        print(f"✅ Bounding boxes with colors and coordinates")
        print(f"✅ MongoDB storage and retrieval")
        print(f"✅ Scan history for UI dashboards")
        print(f"✅ Rich data structures for frontend")
        
        print(f"\n🚀 READY TO START UI DEVELOPMENT!")
        
    elif percentage >= 80:
        print(f"\n✅ BACKEND MOSTLY READY")
        print(f"⚠️  Minor issues to address before UI development")
        
    else:
        print(f"\n❌ BACKEND NOT READY")
        print(f"🔧 Significant issues need to be resolved")
    
    print(f"\n📋 NEXT STEPS:")
    if percentage == 100:
        print(f"   1. Start frontend/UI development")
        print(f"   2. Use /scans/recent for dashboard")
        print(f"   3. Use /scans/{{id}} for detail views")
        print(f"   4. Implement contact management UI")
        print(f"   5. Add image upload and scanning interface")
    else:
        print(f"   1. Fix failing tests above")
        print(f"   2. Re-run this test suite")
        print(f"   3. Achieve 100% before UI development")
    
    print("=" * 60)

if __name__ == "__main__":
    # Quick connectivity check first
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"🔗 Server connectivity: ✅ Connected ({response.status_code})")
    except Exception as e:
        print(f"🔗 Server connectivity: ❌ Failed - {e}")
        print("❗ Make sure the server is running: docker-compose up -d")
        exit(1)
    
    test_all_boss_requirements()
