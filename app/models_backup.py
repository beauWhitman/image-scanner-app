from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

# Simplified Contact model - no complex field mapping
class Contact(BaseModel):
    id: Optional[str] = None
    name: str
    email: str
    phone: Optional[str] = None
    company: Optional[str] = None
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {
        "json_encoders": {
            datetime: lambda v: v.isoformat() if v else None
        }
    }

class ContactCreate(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    company: Optional[str] = None
    notes: Optional[str] = None

class ContactUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    notes: Optional[str] = None

# Image scanning models for ML/AI analysis
class BoundingBox(BaseModel):
    """Bounding box coordinates for detected objects"""
    x: float = Field(..., description="X coordinate of top-left corner")
    y: float = Field(..., description="Y coordinate of top-left corner")
    width: float = Field(..., description="Width of bounding box")
    height: float = Field(..., description="Height of bounding box")

class Detection(BaseModel):
    """Individual object detection result"""
    label: str = Field(..., description="Object class/label (e.g., 'person', 'car')")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence score")
    bbox: BoundingBox = Field(..., description="Bounding box coordinates")
    color: str = Field(..., description="Color used for annotation (hex format like #FF0000)")
    
class ImageScanResult(BaseModel):
    """Complete image scan result with object detection and analysis"""
    id: Optional[str] = Field(default=None, alias="_id")
    filename: str = Field(..., description="Original uploaded filename")
    original_image_base64: str = Field(..., description="Original uploaded image (base64 encoded)")
    annotated_image_base64: str = Field(..., description="Image with colored bounding boxes drawn on detected objects")
    detections: List[Detection] = Field(default=[], description="List of detected objects with coordinates and metadata")
    scan_timestamp: datetime = Field(default_factory=datetime.now, description="When the scan was performed")
    processing_time_seconds: float = Field(..., ge=0.0, description="Time taken to process the image")
    models_used: List[str] = Field(default=[], description="List of AI models used for analysis")
    image_info: Optional[Dict[str, Any]] = Field(default=None, description="Additional image metadata")
    
    model_config = {
        "populate_by_name": True,
        "json_encoders": {
            datetime: lambda v: v.isoformat()
        }
    }

# In-memory storage for contacts (fallback when MongoDB is not available)
contacts_db: List[Contact] = []
contact_id_counter = 1
