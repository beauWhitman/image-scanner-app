import pytest
from fastapi.testclient import TestClient

class TestBasicEndpoints:
    """Test basic API endpoints"""
    
    def test_root_endpoint(self, client: TestClient):
        """Test the root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "Contact" in data["message"]
    
    def test_health_endpoint(self, client: TestClient):
        """Test the health endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "database" in data
    
    def test_ml_status_endpoint(self, client: TestClient):
        """Test the ML status endpoint"""
        response = client.get("/ml/status")
        assert response.status_code == 200
        data = response.json()
        assert "ml_available" in data
        assert "services" in data

class TestContactsCRUD:
    """Test CRUD operations for contacts"""
    
    def test_get_empty_contacts(self, client: TestClient):
        """Test getting contacts when database is empty"""
        response = client.get("/contacts")
        assert response.status_code == 200
        assert response.json() == []
    
    def test_create_contact(self, client: TestClient, sample_contact):
        """Test creating a new contact"""
        response = client.post("/contacts", json=sample_contact)
        assert response.status_code == 200
        
        data = response.json()
        assert data["name"] == sample_contact["name"]
        assert data["email"] == sample_contact["email"]
        assert data["phone"] == sample_contact["phone"]
        assert "id" in data or "_id" in data
        assert "created_at" in data
    
    def test_create_contact_invalid_email(self, client: TestClient):
        """Test creating contact with invalid email"""
        invalid_contact = {
            "name": "John Doe",
            "email": "invalid-email",
            "phone": "555-1234"
        }
        response = client.post("/contacts", json=invalid_contact)
        assert response.status_code == 422  # Validation error
    
    def test_create_contact_missing_name(self, client: TestClient):
        """Test creating contact without required name field"""
        invalid_contact = {
            "email": "john@example.com",
            "phone": "555-1234"
        }
        response = client.post("/contacts", json=invalid_contact)
        assert response.status_code == 422  # Validation error
    
    def test_get_contacts_after_creation(self, client: TestClient, sample_contact):
        """Test getting contacts after creating one"""
        # Create a contact
        create_response = client.post("/contacts", json=sample_contact)
        assert create_response.status_code == 200
        
        # Get all contacts
        get_response = client.get("/contacts")
        assert get_response.status_code == 200
        
        contacts = get_response.json()
        assert len(contacts) == 1
        assert contacts[0]["name"] == sample_contact["name"]
    
    def test_get_contact_by_id(self, client: TestClient, sample_contact):
        """Test getting a specific contact by ID"""
        # Create a contact
        create_response = client.post("/contacts", json=sample_contact)
        created_contact = create_response.json()
        contact_id = created_contact.get("id") or created_contact.get("_id")
        
        # Get the contact by ID
        get_response = client.get(f"/contacts/{contact_id}")
        assert get_response.status_code == 200
        
        contact = get_response.json()
        assert contact["name"] == sample_contact["name"]
    
    def test_get_nonexistent_contact(self, client: TestClient):
        """Test getting a contact that doesn't exist"""
        # Use a valid ObjectId format for MongoDB compatibility
        fake_id = "507f1f77bcf86cd799439011"
        response = client.get(f"/contacts/{fake_id}")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_update_contact(self, client: TestClient, sample_contact, sample_contact_update):
        """Test updating an existing contact"""
        # Create a contact
        create_response = client.post("/contacts", json=sample_contact)
        created_contact = create_response.json()
        contact_id = created_contact.get("id") or created_contact.get("_id")
        
        # Update the contact
        update_response = client.put(f"/contacts/{contact_id}", json=sample_contact_update)
        assert update_response.status_code == 200
        
        updated_contact = update_response.json()
        assert updated_contact["name"] == sample_contact_update["name"]
        assert updated_contact["email"] == sample_contact_update["email"]
    
    def test_update_nonexistent_contact(self, client: TestClient, sample_contact_update):
        """Test updating a contact that doesn't exist"""
        fake_id = "507f1f77bcf86cd799439011"
        response = client.put(f"/contacts/{fake_id}", json=sample_contact_update)
        assert response.status_code == 404
    
    def test_delete_contact(self, client: TestClient, sample_contact):
        """Test deleting an existing contact"""
        # Create a contact
        create_response = client.post("/contacts", json=sample_contact)
        created_contact = create_response.json()
        contact_id = created_contact.get("id") or created_contact.get("_id")
        
        # Delete the contact
        delete_response = client.delete(f"/contacts/{contact_id}")
        assert delete_response.status_code == 200
        assert "deleted" in delete_response.json()["message"].lower()
        
        # Verify the contact is gone
        get_response = client.get(f"/contacts/{contact_id}")
        assert get_response.status_code == 404
    
    def test_delete_nonexistent_contact(self, client: TestClient):
        """Test deleting a contact that doesn't exist"""
        fake_id = "507f1f77bcf86cd799439011"
        response = client.delete(f"/contacts/{fake_id}")
        assert response.status_code == 404

class TestContactValidation:
    """Test contact data validation"""
    
    def test_email_validation(self, client: TestClient):
        """Test various email formats"""
        valid_emails = [
            "test@example.com",
            "user.name@domain.co.uk",
            "firstname+lastname@company.org"
        ]
        
        invalid_emails = [
            "invalid-email",
            "@domain.com",
            "user@",
            "user name@domain.com"
        ]
        
        # Test valid emails
        for email in valid_emails:
            contact = {"name": "Test User", "email": email}
            response = client.post("/contacts", json=contact)
            assert response.status_code == 200, f"Valid email {email} was rejected"
        
        # Test invalid emails
        for email in invalid_emails:
            contact = {"name": "Test User", "email": email}
            response = client.post("/contacts", json=contact)
            assert response.status_code == 422, f"Invalid email {email} was accepted"
    
    def test_name_length_validation(self, client: TestClient):
        """Test name length validation"""
        # Test empty name
        response = client.post("/contacts", json={
            "name": "",
            "email": "test@example.com"
        })
        assert response.status_code == 422
        
        # Test very long name (over 100 characters)
        long_name = "a" * 101
        response = client.post("/contacts", json={
            "name": long_name,
            "email": "test@example.com"
        })
        assert response.status_code == 422
        
        # Test valid name
        response = client.post("/contacts", json={
            "name": "Valid Name",
            "email": "test@example.com"
        })
        assert response.status_code == 200
