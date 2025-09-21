#!/usr/bin/env python3
"""
Authentication Test Script
This script tests the authentication endpoints of the API
"""

import requests
import json
import sys
from datetime import datetime

# Configuration
API_BASE_URL = "http://localhost:8000"

def print_header(title):
    """Print a formatted header"""
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)

def print_response(response, title="Response"):
    """Print formatted response"""
    print(f"\n{title}:")
    print(f"Status Code: {response.status_code}")
    if response.headers.get('content-type', '').startswith('application/json'):
        try:
            print(f"Response Body: {json.dumps(response.json(), indent=2)}")
        except:
            print(f"Response Body: {response.text}")
    else:
        print(f"Response Body: {response.text}")

def test_user_registration():
    """Test user registration"""
    print_header("Testing User Registration")
    
    user_data = {
        "username": "testuser",
        "email": "test@example.com",
        "full_name": "Test User",
        "password": "TestPass123!",
        "role": "user"
    }
    
    try:
        response = requests.post(f"{API_BASE_URL}/auth/register", json=user_data)
        print_response(response, "User Registration")
        
        if response.status_code == 201:
            print("✅ User registration successful!")
            return True
        else:
            print("❌ User registration failed!")
            return False
    except Exception as e:
        print(f"❌ Error during registration: {e}")
        return False

def test_user_login():
    """Test user login"""
    print_header("Testing User Login")
    
    login_data = {
        "username": "testuser",
        "password": "TestPass123!"
    }
    
    try:
        response = requests.post(f"{API_BASE_URL}/auth/login-json", json=login_data)
        print_response(response, "User Login")
        
        if response.status_code == 200:
            token_data = response.json()
            print("✅ User login successful!")
            return token_data.get("access_token")
        else:
            print("❌ User login failed!")
            return None
    except Exception as e:
        print(f"❌ Error during login: {e}")
        return None

def test_protected_endpoint(token):
    """Test accessing protected endpoint with token"""
    print_header("Testing Protected Endpoint Access")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        # Test getting user profile
        response = requests.get(f"{API_BASE_URL}/auth/me", headers=headers)
        print_response(response, "Get User Profile")
        
        if response.status_code == 200:
            print("✅ Protected endpoint access successful!")
        else:
            print("❌ Protected endpoint access failed!")
            
        # Test getting contacts (protected endpoint)
        response = requests.get(f"{API_BASE_URL}/contacts", headers=headers)
        print_response(response, "Get Contacts (Protected)")
        
        if response.status_code == 200:
            print("✅ Contacts endpoint access successful!")
        else:
            print("❌ Contacts endpoint access failed!")
            
    except Exception as e:
        print(f"❌ Error accessing protected endpoint: {e}")

def test_unauthorized_access():
    """Test accessing protected endpoint without token"""
    print_header("Testing Unauthorized Access")
    
    try:
        response = requests.get(f"{API_BASE_URL}/auth/me")
        print_response(response, "Unauthorized Access to Profile")
        
        if response.status_code in [401, 403]:
            print("✅ Unauthorized access properly blocked!")
        else:
            print("❌ Unauthorized access not properly blocked!")
            
        response = requests.get(f"{API_BASE_URL}/contacts")
        print_response(response, "Unauthorized Access to Contacts")
        
        if response.status_code in [401, 403]:
            print("✅ Unauthorized contact access properly blocked!")
        else:
            print("❌ Unauthorized contact access not properly blocked!")
            
    except Exception as e:
        print(f"❌ Error testing unauthorized access: {e}")

def test_admin_registration():
    """Test admin user registration"""
    print_header("Testing Admin Registration")
    
    admin_data = {
        "username": "admin",
        "email": "admin@example.com",
        "full_name": "Admin User",
        "password": "AdminPass123!",
        "role": "admin"
    }
    
    try:
        response = requests.post(f"{API_BASE_URL}/auth/register", json=admin_data)
        print_response(response, "Admin Registration")
        
        if response.status_code == 201:
            print("✅ Admin registration successful!")
            return True
        else:
            print("❌ Admin registration failed!")
            return False
    except Exception as e:
        print(f"❌ Error during admin registration: {e}")
        return False

def test_admin_functionality():
    """Test admin-specific functionality"""
    print_header("Testing Admin Functionality")
    
    # Login as admin
    login_data = {
        "username": "admin",
        "password": "AdminPass123!"
    }
    
    try:
        response = requests.post(f"{API_BASE_URL}/auth/login-json", json=login_data)
        
        if response.status_code == 200:
            admin_token = response.json().get("access_token")
            headers = {"Authorization": f"Bearer {admin_token}"}
            
            # Test listing users
            response = requests.get(f"{API_BASE_URL}/auth/users", headers=headers)
            print_response(response, "Admin List Users")
            
            if response.status_code == 200:
                users = response.json()
                print(f"✅ Admin can list users! Found {len(users)} users.")
            else:
                print("❌ Admin cannot list users!")
                
        else:
            print("❌ Admin login failed!")
            
    except Exception as e:
        print(f"❌ Error testing admin functionality: {e}")

def test_api_health():
    """Test if API is running"""
    print_header("Testing API Health")
    
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        print_response(response, "Health Check")
        
        if response.status_code == 200:
            print("✅ API is healthy!")
            return True
        else:
            print("❌ API health check failed!")
            return False
    except Exception as e:
        print(f"❌ Error connecting to API: {e}")
        print("Make sure the API server is running on http://localhost:8000")
        return False

def main():
    """Main test function"""
    print("🔐 Authentication System Test Suite")
    print(f"Testing API at: {API_BASE_URL}")
    print(f"Timestamp: {datetime.now()}")
    
    # Test API health first
    if not test_api_health():
        print("\n❌ Cannot connect to API. Exiting.")
        sys.exit(1)
    
    # Test unauthorized access
    test_unauthorized_access()
    
    # Test user registration and login
    if test_user_registration():
        token = test_user_login()
        if token:
            test_protected_endpoint(token)
    
    # Test admin functionality
    if test_admin_registration():
        test_admin_functionality()
    
    print_header("Test Suite Complete")
    print("🎉 Authentication testing finished!")
    print("\nNext steps:")
    print("1. Check the API logs for any errors")
    print("2. Visit http://localhost:8000/docs to explore the API documentation")
    print("3. Use the tokens from successful logins to test other endpoints")

if __name__ == "__main__":
    main()
