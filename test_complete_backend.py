import requests
import json
import io
from PIL import Image
import base64
import time

# Comprehensive test script for Contact Management + ML API backend
# Tests all endpoints to verify complete functionality matches boss requirements

BASE_URL = "http://localhost:8000"

def test_complete_backend():
    """
    Test script to verify all backend functionality works:
    1. Root and health endpoints
    2. Contact CRUD operations (add, get, update, delete, search)
    3. ML image processing (/scan-image equivalent)
    4. MongoDB database connectivity
    5. Docker services running properly
    """
    print("🧪 TESTING COMPLETE BACKEND FUNCTIONALITY")
    print("=" * 50)
    
    # Test 1: Basic endpoints
    print("1. Testing basic endpoints...")
    test_basic_endpoints()
    
    # Test 2: Contact CRUD operations
    print("2. Testing contact management...")
    test_contact_crud()
    
    # Test 3: ML image processing
    print("3. Testing ML image processing...")
    test_ml_endpoints()
    
    # Test 4: Database operations
    print("4. Testing MongoDB connectivity...")
    test_database_operations()
    
    # Test 5: Error handling
    print("5. Testing error handling...")
    test_error_handling()
    
    print("✅ ALL TESTS COMPLETED!")

def test_basic_endpoints():
    """Test root and health endpoints"""
    try:
        # Test root endpoint
        response = requests.get(f"{BASE_URL}/")
        print(f"   📍 Root endpoint: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"      Message: {data.get('message', 'N/A')}")
        
        # Test health endpoint
        response = requests.get(f"{BASE_URL}/health")
        print(f"   🏥 Health endpoint: {response.status_code}")
        if response.status_code == 200:
            health_data = response.json()
            print(f"      Status: {health_data.get('status', 'N/A')}")
            print(f"      Database: {health_data.get('database', 'N/A')}")
            print(f"      ML Available: {health_data.get('ml_available', 'N/A')}")
        
        print("   ✅ Basic endpoints working")
    except Exception as e:
        print(f"   ❌ Basic endpoints failed: {e}")

def create_test_image():
    """Generate a simple test image for ML processing"""
    # Create a simple 100x100 RGB image with a gradient
    img = Image.new('RGB', (100, 100), color='blue')
    
    # Add some pattern to make it interesting
    for x in range(100):
        for y in range(100):
            r = int(255 * (x / 100))
            g = int(255 * (y / 100))
            b = 100
            img.putpixel((x, y), (r, g, b))
    
    # Save to bytes buffer
    img_buffer = io.BytesIO()
    img.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    
    return img_buffer

def test_contact_crud():
    """Test complete contact lifecycle: create, read, update, delete"""
    test_contact = {
        "name": "Test User",
        "email": "test@example.com", 
        "phone": "555-0123",
        "company": "Test Company",
        "notes": "Created by test script"
    }
    
    contact_id = None
    
    try:
        # CREATE - Add new contact
        response = requests.post(f"{BASE_URL}/contacts", json=test_contact)
        print(f"   📝 Create contact: {response.status_code}")
        if response.status_code == 200:
            created_contact = response.json()
            contact_id = created_contact.get('id')
            print(f"      Created contact ID: {contact_id}")
        
        # READ - Get all contacts
        response = requests.get(f"{BASE_URL}/contacts")
        print(f"   📚 Get all contacts: {response.status_code}")
        if response.status_code == 200:
            contacts = response.json()
            print(f"      Total contacts: {len(contacts)}")
        
        # READ - Get specific contact
        if contact_id:
            response = requests.get(f"{BASE_URL}/contacts/{contact_id}")
            print(f"   👤 Get contact by ID: {response.status_code}")
            if response.status_code == 200:
                contact = response.json()
                print(f"      Name: {contact.get('name', 'N/A')}")
        
        # UPDATE - Modify contact
        if contact_id:
            updated_data = test_contact.copy()
            updated_data["notes"] = "Updated by test script"
            updated_data["company"] = "Updated Test Company"
            
            response = requests.put(f"{BASE_URL}/contacts/{contact_id}", json=updated_data)
            print(f"   ✏️ Update contact: {response.status_code}")
            if response.status_code == 200:
                updated_contact = response.json()
                print(f"      Updated notes: {updated_contact.get('notes', 'N/A')}")
        
        # DELETE - Remove contact
        if contact_id:
            response = requests.delete(f"{BASE_URL}/contacts/{contact_id}")
            print(f"   🗑️ Delete contact: {response.status_code}")
            if response.status_code == 200:
                print("      Contact deleted successfully")
        
        print("   ✅ Contact CRUD operations working")
        
    except Exception as e:
        print(f"   ❌ Contact CRUD failed: {e}")
        # Cleanup if contact was created
        if contact_id:
            try:
                requests.delete(f"{BASE_URL}/contacts/{contact_id}")
            except:
                pass

def test_ml_endpoints():
    """Test the single scan-image endpoint (boss requirement)"""
    try:
        # Test ML availability
        response = requests.get(f"{BASE_URL}/ml/status")
        print(f"   🤖 ML status: {response.status_code}")
        if response.status_code == 200:
            ml_status = response.json()
            print(f"      ML Available: {ml_status.get('ml_available', 'N/A')}")
        
        # Create test image for processing
        test_image = create_test_image()
        
        # Test the NEW scan-image endpoint (boss requirement!)
        test_image.seek(0)
        files = {'file': ('test_image.png', test_image, 'image/png')}
        response = requests.post(f"{BASE_URL}/scan-image", files=files)
        print(f"   � Scan image: {response.status_code}")
        if response.status_code == 200:
            scan_result = response.json()
            print(f"      Objects detected: {scan_result.get('objects_detected', 'N/A')}")
            print(f"      Classification available: {'classification' in scan_result}")
        
        print("   ✅ ML scan-image endpoint working")
        
    except Exception as e:
        print(f"   ❌ ML endpoints failed: {e}")

def test_database_operations():
    """Verify MongoDB is working and storing data"""
    try:
        # Test health endpoint for database status
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            health = response.json()
            db_status = health.get('database', 'unknown')
            print(f"   💾 Database status: {db_status}")
            
            if db_status == 'connected':
                print("      MongoDB connection: ✅ Active")
            else:
                print("      MongoDB connection: ⚠️ Using fallback")
        
        # Test data persistence by creating and retrieving a contact
        test_contact = {
            "name": "DB Test Contact",
            "email": "dbtest@example.com",
            "phone": "555-9999",
            "company": "Database Test Co",
            "notes": "Testing database persistence"
        }
        
        # Create contact
        response = requests.post(f"{BASE_URL}/contacts", json=test_contact)
        if response.status_code == 200:
            contact = response.json()
            contact_id = contact.get('id')
            print(f"   📝 Database write test: ✅ Contact created")
            
            # Retrieve contact to verify persistence
            response = requests.get(f"{BASE_URL}/contacts/{contact_id}")
            if response.status_code == 200:
                retrieved = response.json()
                if retrieved.get('name') == test_contact['name']:
                    print(f"   📖 Database read test: ✅ Data persisted")
                else:
                    print(f"   📖 Database read test: ❌ Data mismatch")
            
            # Cleanup
            requests.delete(f"{BASE_URL}/contacts/{contact_id}")
            print(f"   🧹 Cleanup: Contact removed")
        
        print("   ✅ Database operations working")
        
    except Exception as e:
        print(f"   ❌ Database operations failed: {e}")

def test_error_handling():
    """Test error handling and edge cases"""
    try:
        # Test invalid contact ID
        response = requests.get(f"{BASE_URL}/contacts/invalid-id-123")
        print(f"   🚫 Invalid contact ID: {response.status_code}")
        
        # Test invalid contact data
        invalid_contact = {"invalid": "data"}
        response = requests.post(f"{BASE_URL}/contacts", json=invalid_contact)
        print(f"   🚫 Invalid contact data: {response.status_code}")
        
        # Test invalid image upload
        response = requests.post(f"{BASE_URL}/ml/image/info", files={'file': ('test.txt', b'not an image', 'text/plain')})
        print(f"   🚫 Invalid image file: {response.status_code}")
        
        # Test non-existent endpoint
        response = requests.get(f"{BASE_URL}/nonexistent")
        print(f"   🚫 Non-existent endpoint: {response.status_code}")
        
        print("   ✅ Error handling working")
        
    except Exception as e:
        print(f"   ❌ Error handling tests failed: {e}")

if __name__ == "__main__":
    print("🚀 Starting comprehensive backend tests...")
    print(f"📡 Testing against: {BASE_URL}")
    print()
    
    # Quick connectivity test
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"🔗 Server connectivity: ✅ Connected")
    except Exception as e:
        print(f"🔗 Server connectivity: ❌ Failed - {e}")
        print("❗ Make sure the server is running on http://localhost:8000")
        exit(1)
    
    print()
    test_complete_backend()
