import cv2
import numpy as np
from PIL import Image
import torch
import torchvision.transforms as transforms
from transformers import pipeline
import io
import base64
from typing import Optional, Dict, Any

class ImageProcessingService:
    """Service for computer vision and image processing operations"""
    
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"Using device: {self.device}")
        
        # Initialize image classification pipeline (optional - loads on demand)
        self._classifier = None
        
        # Standard image transforms
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                               std=[0.229, 0.224, 0.225])
        ])
    
    def base64_to_image(self, base64_string: str) -> Image.Image:
        """Convert base64 string to PIL Image"""
        try:
            # Remove data URL prefix if present
            if "," in base64_string:
                base64_string = base64_string.split(",")[1]
            
            image_data = base64.b64decode(base64_string)
            image = Image.open(io.BytesIO(image_data))
            return image.convert("RGB")
        except Exception as e:
            raise ValueError(f"Invalid image data: {str(e)}")
    
    def image_to_base64(self, image: Image.Image, format: str = "JPEG") -> str:
        """Convert PIL Image to base64 string"""
        buffer = io.BytesIO()
        image.save(buffer, format=format)
        image_base64 = base64.b64encode(buffer.getvalue()).decode()
        return f"data:image/{format.lower()};base64,{image_base64}"
    
    def resize_image(self, image: Image.Image, width: int, height: int) -> Image.Image:
        """Resize image to specified dimensions"""
        return image.resize((width, height), Image.Resampling.LANCZOS)
    
    def detect_edges(self, image: Image.Image, threshold1: int = 100, threshold2: int = 200) -> Image.Image:
        """Detect edges using Canny edge detection"""
        # Convert PIL to OpenCV format
        cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        
        # Convert to grayscale
        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        
        # Apply Canny edge detection
        edges = cv2.Canny(gray, threshold1, threshold2)
        
        # Convert back to PIL Image
        edges_rgb = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
        return Image.fromarray(edges_rgb)
    
    def apply_blur(self, image: Image.Image, blur_radius: int = 15) -> Image.Image:
        """Apply Gaussian blur to image"""
        cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        blurred = cv2.GaussianBlur(cv_image, (blur_radius, blur_radius), 0)
        blurred_rgb = cv2.cvtColor(blurred, cv2.COLOR_BGR2RGB)
        return Image.fromarray(blurred_rgb)
    
    def classify_image(self, image: Image.Image) -> Dict[str, Any]:
        """Classify image using pre-trained model"""
        try:
            if self._classifier is None:
                print("Loading image classification model...")
                self._classifier = pipeline(
                    "image-classification",
                    model="google/vit-base-patch16-224",
                    device=0 if torch.cuda.is_available() else -1
                )
            
            results = self._classifier(image)
            return {
                "predictions": [
                    {"label": result["label"], "confidence": round(result["score"], 4)}
                    for result in results[:3]  # Top 3 predictions
                ]
            }
        except Exception as e:
            return {"error": f"Classification failed: {str(e)}"}
    
    def get_image_info(self, image: Image.Image) -> Dict[str, Any]:
        """Get basic information about the image"""
        return {
            "width": image.width,
            "height": image.height,
            "mode": image.mode,
            "format": image.format,
            "size_bytes": len(image.tobytes())
        }

# Global service instance
image_service = ImageProcessingService()
