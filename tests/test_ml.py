import pytest
from fastapi.testclient import TestClient
import io
from PIL import Image
import base64

class TestMLEndpoints:
    """Test Machine Learning and Computer Vision endpoints"""
    
    def create_test_image(self, width=100, height=100, color=(255, 0, 0)):
        """Create a simple test image"""
        image = Image.new('RGB', (width, height), color)
        img_buffer = io.BytesIO()
        image.save(img_buffer, format='JPEG')
        img_buffer.seek(0)
        return img_buffer
    
    def test_ml_status(self, client: TestClient):
        """Test ML status endpoint"""
        response = client.get("/ml/status")
        assert response.status_code == 200
        
        data = response.json()
        assert "ml_available" in data
        assert "services" in data
        
        if data["ml_available"]:
            assert len(data["services"]) > 0
    
    def test_image_info_upload(self, client: TestClient):
        """Test image info endpoint with file upload"""
        test_image = self.create_test_image()
        
        response = client.post(
            "/ml/image/info",
            files={"file": ("test.jpg", test_image, "image/jpeg")}
        )
        
        # Should work regardless of ML availability
        if response.status_code == 503:
            # ML not available
            assert "not available" in response.json()["detail"]
        else:
            # ML available
            assert response.status_code == 200
            data = response.json()
            assert "width" in data
            assert "height" in data
            assert "filename" in data
            assert data["width"] == 100
            assert data["height"] == 100
    
    def test_image_resize(self, client: TestClient):
        """Test image resize endpoint"""
        test_image = self.create_test_image(200, 200)
        
        response = client.post(
            "/ml/image/resize?width=50&height=50",
            files={"file": ("test.jpg", test_image, "image/jpeg")}
        )
        
        if response.status_code == 503:
            # ML not available
            assert "not available" in response.json()["detail"]
        else:
            # ML available
            assert response.status_code == 200
            data = response.json()
            assert data["original_size"]["width"] == 200
            assert data["original_size"]["height"] == 200
            assert data["new_size"]["width"] == 50
            assert data["new_size"]["height"] == 50
            assert "resized_image" in data
    
    def test_edge_detection(self, client: TestClient):
        """Test edge detection endpoint"""
        test_image = self.create_test_image()
        
        response = client.post(
            "/ml/image/edges?threshold1=50&threshold2=150",
            files={"file": ("test.jpg", test_image, "image/jpeg")}
        )
        
        if response.status_code == 503:
            # ML not available
            assert "not available" in response.json()["detail"]
        else:
            # ML available
            assert response.status_code == 200
            data = response.json()
            assert "original_image" in data
            assert "edges_image" in data
            assert "parameters" in data
            assert data["parameters"]["threshold1"] == 50
            assert data["parameters"]["threshold2"] == 150
    
    def test_image_blur(self, client: TestClient):
        """Test image blur endpoint"""
        test_image = self.create_test_image()
        
        response = client.post(
            "/ml/image/blur?blur_radius=10",
            files={"file": ("test.jpg", test_image, "image/jpeg")}
        )
        
        if response.status_code == 503:
            # ML not available
            assert "not available" in response.json()["detail"]
        else:
            # ML available
            assert response.status_code == 200
            data = response.json()
            assert "original_image" in data
            assert "blurred_image" in data
            assert data["blur_radius"] == 10
    
    def test_image_classification(self, client: TestClient):
        """Test image classification endpoint"""
        test_image = self.create_test_image()
        
        response = client.post(
            "/ml/image/classify",
            files={"file": ("test.jpg", test_image, "image/jpeg")}
        )
        
        if response.status_code == 503:
            # ML not available
            assert "not available" in response.json()["detail"]
        else:
            # ML available
            assert response.status_code == 200
            data = response.json()
            assert "filename" in data
            assert "image_info" in data
            assert "classification" in data
    
    def test_invalid_image_upload(self, client: TestClient):
        """Test uploading invalid image data"""
        # Create invalid image data
        invalid_data = io.BytesIO(b"not an image")
        
        response = client.post(
            "/ml/image/info",
            files={"file": ("test.txt", invalid_data, "text/plain")}
        )
        
        if response.status_code != 503:  # If ML is available
            assert response.status_code == 400
            assert "Invalid image" in response.json()["detail"]
    
    def test_missing_file_upload(self, client: TestClient):
        """Test endpoints without file upload"""
        response = client.post("/ml/image/info")
        assert response.status_code == 422  # FastAPI validation error
