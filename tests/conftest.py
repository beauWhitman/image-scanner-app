import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient
import asyncio
import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.main import app
from app.models import contacts_db, contact_id_counter

@pytest.fixture
def client():
    """Create a test client for the FastAPI app"""
    return TestClient(app)

@pytest.fixture
async def async_client():
    """Create an async test client for the FastAPI app"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

@pytest.fixture(autouse=True)
def clean_database():
    """Clean the in-memory database before each test"""
    global contacts_db, contact_id_counter
    contacts_db.clear()
    # Reset the counter
    import app.models
    app.models.contact_id_counter = 1
    yield
    # Clean up after test
    contacts_db.clear()

@pytest.fixture
def sample_contact():
    """Sample contact data for testing"""
    return {
        "name": "John Doe",
        "email": "john@example.com",
        "phone": "555-1234"
    }

@pytest.fixture
def sample_contact_update():
    """Sample contact update data for testing"""
    return {
        "name": "John Smith",
        "email": "johnsmith@example.com",
        "phone": "555-5678"
    }
