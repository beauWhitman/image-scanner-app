import pytest
import asyncio
from httpx import AsyncClient
from app.main import app

class TestAsyncEndpoints:
    """Test async functionality of the API"""
    
    @pytest.mark.asyncio
    async def test_async_get_contacts(self, async_client: AsyncClient):
        """Test getting contacts asynchronously"""
        response = await async_client.get("/contacts")
        assert response.status_code == 200
        assert response.json() == []
    
    @pytest.mark.asyncio
    async def test_async_create_contact(self, async_client: AsyncClient):
        """Test creating a contact asynchronously"""
        contact_data = {
            "name": "Async User",
            "email": "async@example.com",
            "phone": "555-0000"
        }
        
        response = await async_client.post("/contacts", json=contact_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["name"] == contact_data["name"]
        assert data["email"] == contact_data["email"]
    
    @pytest.mark.asyncio
    async def test_async_health_check(self, async_client: AsyncClient):
        """Test health check asynchronously"""
        response = await async_client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "ok"
    
    @pytest.mark.asyncio
    async def test_async_ml_status(self, async_client: AsyncClient):
        """Test ML status asynchronously"""
        response = await async_client.get("/ml/status")
        assert response.status_code == 200
        
        data = response.json()
        assert "ml_available" in data
    
    @pytest.mark.asyncio
    async def test_concurrent_requests(self, async_client: AsyncClient):
        """Test handling multiple concurrent requests"""
        # Create multiple contact creation tasks
        tasks = []
        for i in range(5):
            contact_data = {
                "name": f"User {i}",
                "email": f"user{i}@example.com",
                "phone": f"555-000{i}"
            }
            task = async_client.post("/contacts", json=contact_data)
            tasks.append(task)
        
        # Execute all tasks concurrently
        responses = await asyncio.gather(*tasks)
        
        # Verify all requests succeeded
        for response in responses:
            assert response.status_code == 200
        
        # Verify all contacts were created
        get_response = await async_client.get("/contacts")
        contacts = get_response.json()
        assert len(contacts) == 5
