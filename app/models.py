from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

# ================================================================================
# IMAGE SCANNING MODELS ONLY
# ================================================================================

class BoundingBox(BaseModel):
    """Bounding box coordinates for detected objects"""
    x: float = Field(..., description="X coordinate of top-left corner")
    y: float = Field(..., description="Y coordinate of top-left corner") 
    width: float = Field(..., description="Width of bounding box")
    height: float = Field(..., description="Height of bounding box")

class Detection(BaseModel):
    """Detection result from AI models (objects or text)"""
    type: str = Field(..., description="Detection type: 'object' or 'text'")
    class_name: Optional[str] = Field(default=None, description="Detected object class name (for objects)")
    text: Optional[str] = Field(default=None, description="Detected text content (for text)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence score")
    bounding_box: BoundingBox = Field(..., description="Bounding box coordinates")
    color: str = Field(..., description="Hex color code for visualization")
    category: Optional[str] = Field(default=None, description="Object category (person, vehicle, animal, etc.)")
    model: Optional[str] = Field(default=None, description="AI model that made this detection")

class ImageScanResult(BaseModel):
    """Complete image scan result with AI analysis"""
    id: Optional[str] = Field(default=None, description="Unique scan ID from database")
    filename: str = Field(..., description="Original filename")
    original_image_base64: str = Field(..., description="Base64 encoded original image")
    annotated_image_base64: str = Field(..., description="Base64 encoded image with bounding boxes")
    detections: List[Detection] = Field(default_factory=list, description="List of detected objects")
    scan_timestamp: datetime = Field(default_factory=datetime.now, description="When the scan was performed")
    processing_time_seconds: float = Field(..., description="Time taken to process the image")
    models_used: List[str] = Field(default_factory=list, description="AI models used for analysis")
    image_info: Dict[str, Any] = Field(default_factory=dict, description="Image metadata (width, height, etc.)")

    model_config = {
        "json_encoders": {
            datetime: lambda v: v.isoformat() if v else None
        }
    }

class ScanDashboardItem(BaseModel):
    """Simplified scan data for dashboard display"""
    id: str = Field(..., description="Scan ID")
    filename: str = Field(..., description="Original filename")
    scan_timestamp: datetime = Field(..., description="When the scan was performed")
    processing_time_seconds: float = Field(..., description="Processing time")
    detection_count: int = Field(..., description="Number of objects detected")
    models_used: List[str] = Field(..., description="AI models used")

    model_config = {
        "json_encoders": {
            datetime: lambda v: v.isoformat() if v else None
        }
    }
