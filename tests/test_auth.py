import pytest
import asyncio
from httpx import AsyncClient
from datetime import datetime, timedelta
from app.main import app
from app.auth_service import AuthService
from app.config import Settings
from app.auth_models import UserCreate, UserRole

# Test configuration
settings = Settings()

@pytest.fixture
async def client():
    """Create test client"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

@pytest.fixture
async def auth_service():
    """Create auth service instance"""
    return AuthService(settings)

@pytest.fixture
async def test_user_data():
    """Test user data"""
    return {
        "username": "testuser",
        "email": "test@example.com",
        "full_name": "Test User",
        "password": "TestPass123!",
        "role": UserRole.USER
    }

@pytest.fixture
async def admin_user_data():
    """Test admin user data"""
    return {
        "username": "admin",
        "email": "admin@example.com",
        "full_name": "Admin User",
        "password": "AdminPass123!",
        "role": UserRole.ADMIN
    }

class TestAuthentication:
    """Test authentication functionality"""
    
    async def test_user_registration(self, client, test_user_data):
        """Test user registration"""
        response = await client.post("/auth/register", json=test_user_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["username"] == test_user_data["username"]
        assert data["email"] == test_user_data["email"]
        assert data["role"] == test_user_data["role"]
        assert "id" in data
        assert "hashed_password" not in data  # Should not expose password
    
    async def test_duplicate_username_registration(self, client, test_user_data):
        """Test that duplicate username registration fails"""
        # Register first user
        await client.post("/auth/register", json=test_user_data)
        
        # Try to register with same username
        response = await client.post("/auth/register", json=test_user_data)
        assert response.status_code == 400
        assert "Username already registered" in response.json()["detail"]
    
    async def test_duplicate_email_registration(self, client, test_user_data):
        """Test that duplicate email registration fails"""
        # Register first user
        await client.post("/auth/register", json=test_user_data)
        
        # Try to register with same email but different username
        duplicate_email_user = test_user_data.copy()
        duplicate_email_user["username"] = "differentuser"
        
        response = await client.post("/auth/register", json=duplicate_email_user)
        assert response.status_code == 400
        assert "Email already registered" in response.json()["detail"]
    
    async def test_invalid_password_registration(self, client, test_user_data):
        """Test registration with invalid password"""
        invalid_user = test_user_data.copy()
        invalid_user["password"] = "weak"  # Doesn't meet requirements
        
        response = await client.post("/auth/register", json=invalid_user)
        assert response.status_code == 422  # Validation error
    
    async def test_user_login_form(self, client, test_user_data):
        """Test user login with form data"""
        # First register the user
        await client.post("/auth/register", json=test_user_data)
        
        # Then try to login
        login_data = {
            "username": test_user_data["username"],
            "password": test_user_data["password"]
        }
        
        response = await client.post("/auth/login", data=login_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "expires_in" in data
    
    async def test_user_login_json(self, client, test_user_data):
        """Test user login with JSON data"""
        # First register the user
        await client.post("/auth/register", json=test_user_data)
        
        # Then try to login
        login_data = {
            "username": test_user_data["username"],
            "password": test_user_data["password"]
        }
        
        response = await client.post("/auth/login-json", json=login_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "expires_in" in data
    
    async def test_invalid_login(self, client, test_user_data):
        """Test login with invalid credentials"""
        # Register user
        await client.post("/auth/register", json=test_user_data)
        
        # Try login with wrong password
        login_data = {
            "username": test_user_data["username"],
            "password": "wrongpassword"
        }
        
        response = await client.post("/auth/login-json", json=login_data)
        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]
    
    async def test_get_current_user_profile(self, client, test_user_data):
        """Test getting current user profile"""
        # Register and login
        await client.post("/auth/register", json=test_user_data)
        
        login_response = await client.post("/auth/login-json", json={
            "username": test_user_data["username"],
            "password": test_user_data["password"]
        })
        token = login_response.json()["access_token"]
        
        # Get profile
        headers = {"Authorization": f"Bearer {token}"}
        response = await client.get("/auth/me", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == test_user_data["username"]
        assert data["email"] == test_user_data["email"]
    
    async def test_unauthorized_access(self, client):
        """Test accessing protected endpoint without token"""
        response = await client.get("/auth/me")
        assert response.status_code == 403  # No authorization header
    
    async def test_invalid_token_access(self, client):
        """Test accessing protected endpoint with invalid token"""
        headers = {"Authorization": "Bearer invalidtoken"}
        response = await client.get("/auth/me", headers=headers)
        assert response.status_code == 401
    
    async def test_change_password(self, client, test_user_data):
        """Test password change"""
        # Register and login
        await client.post("/auth/register", json=test_user_data)
        
        login_response = await client.post("/auth/login-json", json={
            "username": test_user_data["username"],
            "password": test_user_data["password"]
        })
        token = login_response.json()["access_token"]
        
        # Change password
        headers = {"Authorization": f"Bearer {token}"}
        change_data = {
            "current_password": test_user_data["password"],
            "new_password": "NewPass123!"
        }
        
        response = await client.post("/auth/change-password", json=change_data, headers=headers)
        assert response.status_code == 200
        assert "Password updated successfully" in response.json()["message"]
        
        # Verify old password no longer works
        old_login_response = await client.post("/auth/login-json", json={
            "username": test_user_data["username"],
            "password": test_user_data["password"]
        })
        assert old_login_response.status_code == 401
        
        # Verify new password works
        new_login_response = await client.post("/auth/login-json", json={
            "username": test_user_data["username"],
            "password": "NewPass123!"
        })
        assert new_login_response.status_code == 200

class TestProtectedEndpoints:
    """Test that contact endpoints are properly protected"""
    
    async def test_contacts_require_auth(self, client):
        """Test that contact endpoints require authentication"""
        # Try to access contacts without auth
        response = await client.get("/contacts")
        assert response.status_code == 403
        
        # Try to create contact without auth
        contact_data = {
            "name": "Test Contact",
            "email": "test@contact.com",
            "phone": "123-456-7890"
        }
        response = await client.post("/contacts", json=contact_data)
        assert response.status_code == 403
    
    async def test_contacts_with_auth(self, client, test_user_data):
        """Test that contact endpoints work with proper authentication"""
        # Register and login
        await client.post("/auth/register", json=test_user_data)
        
        login_response = await client.post("/auth/login-json", json={
            "username": test_user_data["username"],
            "password": test_user_data["password"]
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Now should be able to access contacts
        response = await client.get("/contacts", headers=headers)
        assert response.status_code == 200
        
        # Should be able to create contact
        contact_data = {
            "name": "Test Contact",
            "email": "test@contact.com",
            "phone": "123-456-7890"
        }
        response = await client.post("/contacts", json=contact_data, headers=headers)
        # Note: might be 500 if MongoDB not available, but shouldn't be 403 unauthorized
        assert response.status_code != 403

class TestAdminFunctionality:
    """Test admin-specific functionality"""
    
    async def test_admin_list_users(self, client, admin_user_data, test_user_data):
        """Test that admin can list users"""
        # Register admin and regular user
        await client.post("/auth/register", json=admin_user_data)
        await client.post("/auth/register", json=test_user_data)
        
        # Login as admin
        admin_login = await client.post("/auth/login-json", json={
            "username": admin_user_data["username"],
            "password": admin_user_data["password"]
        })
        admin_token = admin_login.json()["access_token"]
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Admin should be able to list users
        response = await client.get("/auth/users", headers=admin_headers)
        assert response.status_code == 200
        
        users = response.json()
        assert len(users) >= 2  # At least admin and test user
        usernames = [user["username"] for user in users]
        assert admin_user_data["username"] in usernames
        assert test_user_data["username"] in usernames
    
    async def test_regular_user_cannot_list_users(self, client, test_user_data):
        """Test that regular user cannot list users"""
        # Register and login as regular user
        await client.post("/auth/register", json=test_user_data)
        
        login_response = await client.post("/auth/login-json", json={
            "username": test_user_data["username"],
            "password": test_user_data["password"]
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Regular user should not be able to list users
        response = await client.get("/auth/users", headers=headers)
        assert response.status_code == 403

class TestPasswordSecurity:
    """Test password validation and security"""
    
    async def test_password_hashing(self, auth_service):
        """Test that passwords are properly hashed"""
        password = "TestPass123!"
        hashed = auth_service.get_password_hash(password)
        
        # Hash should be different from original
        assert hashed != password
        
        # Should be able to verify
        assert auth_service.verify_password(password, hashed)
        
        # Wrong password should fail
        assert not auth_service.verify_password("wrongpass", hashed)
    
    async def test_jwt_token_creation_and_verification(self, auth_service):
        """Test JWT token creation and verification"""
        data = {"sub": "testuser", "user_id": "123", "role": "user"}
        token = auth_service.create_access_token(data)
        
        # Token should be a string
        assert isinstance(token, str)
        assert len(token) > 0
        
        # Should be able to verify token
        token_data = auth_service.verify_token(token)
        assert token_data.username == "testuser"
        assert token_data.user_id == "123"
        assert token_data.role == "user"
    
    async def test_invalid_jwt_token(self, auth_service):
        """Test that invalid JWT tokens are rejected"""
        with pytest.raises(Exception):  # Should raise HTTPException
            auth_service.verify_token("invalid.token.here")

if __name__ == "__main__":
    pytest.main([__file__])
