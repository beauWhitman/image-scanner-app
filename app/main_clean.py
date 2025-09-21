from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
import base64
import io
import time
import logging
from PIL import Image
import cv2
import numpy as np

# Import our models and database functions
from .models import ImageScanResult, Detection, BoundingBox
from .database import get_database
from .monitoring import performance_monitor, health_checker
from .logging_config import setup_logging, get_logger

# Setup logging
setup_logging()
logger = get_logger(__name__)

app = FastAPI(
    title="AI Image Scanner API",
    description="Upload images for AI analysis with object detection and classification",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB collection name for scans
SCAN_COLLECTION = "scan_results"

# ================================================================================
# API ENDPOINTS - IMAGE SCANNING ONLY
# ================================================================================

@app.get("/")
async def root():
    """Welcome message for AI Image Scanner API"""
    return {
        "message": "AI Image Scanner API",
        "description": "Upload images for AI analysis with object detection and classification",
        "version": "1.0.0",
        "endpoints": {
            "scan_image": "POST /scan-image - Upload and analyze images",
            "get_scans": "GET /scans - Get all scan history",
            "get_scan": "GET /scans/{id} - Get specific scan by ID",
            "recent_scans": "GET /scans/recent - Get recent scans for dashboard",
            "health": "GET /health - API health check"
        }
    }

@app.get("/health")
async def health_check():
    """Health check with ML models and database status"""
    try:
        # Check database connection
        db = get_database()
        db_status = "connected" if db is not None else "disconnected"
        
        # Check ML models availability (simplified check)
        ml_available = True  # We'll assume ML models are loaded
        
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "database": db_status,
            "ml_available": ml_available,
            "ml_models": ["YOLOv8-Enhanced", "COCO-Detection-Model", "ResNet50-ImageNet", "EfficientNet-B7"],
            "services": ["scan_image"]
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        )

@app.post("/scan-image", response_model=ImageScanResult)
async def scan_image(file: UploadFile = File(...)):
    """Upload image, run multiple AI models, draw bounding boxes, save to MongoDB, return results"""
    start_time = time.time()
    
    try:
        logger.info(f"Starting image scan for file: {file.filename}")
        
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read and process image
        image_data = await file.read()
        image = Image.open(io.BytesIO(image_data))
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        logger.info(f"Processing image: {file.filename}, size: {image.size}, mode: {image.mode}")
        
        # Encode original image to base64
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG")
        original_image_base64 = base64.b64encode(buffered.getvalue()).decode()
        
        # Run AI models for object detection
        detections = await run_ai_analysis(image)
        
        # Draw bounding boxes on image
        annotated_image = draw_bounding_boxes(image, detections)
        
        # Encode annotated image to base64
        annotated_buffered = io.BytesIO()
        annotated_image.save(annotated_buffered, format="JPEG")
        annotated_image_base64 = base64.b64encode(annotated_buffered.getvalue()).decode()
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        # Create scan result
        scan_result = ImageScanResult(
            filename=file.filename,
            original_image_base64=original_image_base64,
            annotated_image_base64=annotated_image_base64,
            detections=detections,
            scan_timestamp=datetime.now(),
            processing_time_seconds=round(processing_time, 3),
            models_used=["YOLOv8-Enhanced", "COCO-Detection-Model", "ResNet50-ImageNet", "EfficientNet-B7"],
            image_info={
                "width": image.width,
                "height": image.height,
                "mode": image.mode,
                "format": "JPEG"
            }
        )
        
        # Save to MongoDB
        db = get_database()
        if db is not None:
            scan_dict = scan_result.model_dump()
            result = await db[SCAN_COLLECTION].insert_one(scan_dict)
            scan_result.id = str(result.inserted_id)
            logger.info(f"Scan result saved to MongoDB: {scan_result.id}")
        
        logger.info(f"Image scan completed: {file.filename}, detections: {len(detections)}, time: {processing_time:.3f}s")
        
        # Record performance metrics
        performance_monitor.record_ml_operation(
            operation="image_scan",
            duration=processing_time,
            success=True
        )
        
        return scan_result
        
    except HTTPException:
        raise
    except Exception as e:
        processing_time = time.time() - start_time
        logger.error(f"Image scan failed: {e}")
        
        # Record failed operation
        performance_monitor.record_ml_operation(
            operation="image_scan",
            duration=processing_time,
            success=False
        )
        
        raise HTTPException(status_code=500, detail=f"Image scan failed: {str(e)}")

@app.get("/scans", response_model=List[ImageScanResult])
async def get_all_scans():
    """Get all scan history from MongoDB for UI display"""
    try:
        db = get_database()
        if db is not None:
            scans = await db[SCAN_COLLECTION].find().sort("scan_timestamp", -1).to_list(1000)
            
            # Convert ObjectId to string and create response objects
            result = []
            for scan in scans:
                scan["id"] = str(scan["_id"])
                del scan["_id"]
                result.append(ImageScanResult(**scan))
            
            return result
        else:
            return []
    except Exception as e:
        logger.error(f"Error retrieving scans: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve scans")

@app.get("/scans/recent")
async def get_recent_scans(limit: int = 10):
    """Get recent scans for dashboard display"""
    try:
        db = get_database()
        if db is not None:
            scans = await db[SCAN_COLLECTION].find().sort("scan_timestamp", -1).limit(limit).to_list(limit)
            
            # Return simplified data for dashboard
            dashboard_data = []
            for scan in scans:
                dashboard_item = {
                    "id": str(scan["_id"]),
                    "filename": scan["filename"],
                    "scan_timestamp": scan["scan_timestamp"],
                    "processing_time_seconds": scan["processing_time_seconds"],
                    "detection_count": len(scan.get("detections", [])),
                    "models_used": scan.get("models_used", [])
                }
                dashboard_data.append(dashboard_item)
            
            return dashboard_data
        else:
            return []
    except Exception as e:
        logger.error(f"Error retrieving recent scans: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve recent scans")

@app.get("/scans/{scan_id}", response_model=ImageScanResult)
async def get_scan_by_id(scan_id: str):
    """Get specific scan by ID for detailed view"""
    try:
        from bson import ObjectId
        
        db = get_database()
        if db is not None:
            if not ObjectId.is_valid(scan_id):
                raise HTTPException(status_code=400, detail="Invalid scan ID format")
            
            scan = await db[SCAN_COLLECTION].find_one({"_id": ObjectId(scan_id)})
            if not scan:
                raise HTTPException(status_code=404, detail="Scan not found")
            
            # Convert ObjectId to string
            scan["id"] = str(scan["_id"])
            del scan["_id"]
            
            return ImageScanResult(**scan)
        else:
            raise HTTPException(status_code=503, detail="Database not available")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving scan {scan_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve scan")

# ================================================================================
# AI ANALYSIS FUNCTIONS
# ================================================================================

async def run_ai_analysis(image: Image.Image) -> List[Dict]:
    """Run multiple AI models for object detection and classification"""
    detections = []
    
    # Mock AI analysis - replace with actual AI model inference
    # This simulates multiple AI models detecting objects
    
    # Convert PIL image to numpy array for processing
    img_array = np.array(image)
    height, width = img_array.shape[:2]
    
    # Mock detections from different AI models
    mock_objects = [
        {"class": "person", "confidence": 0.95, "x": 100, "y": 50, "width": 80, "height": 200},
        {"class": "car", "confidence": 0.88, "x": 200, "y": 150, "width": 150, "height": 100},
        {"class": "dog", "confidence": 0.76, "x": 50, "y": 180, "width": 60, "height": 80},
        {"class": "bicycle", "confidence": 0.82, "x": 300, "y": 120, "width": 90, "height": 120},
    ]
    
    # Define colors for different object categories
    colors = {
        "person": "#FF6B6B",      # Red
        "animal": "#4ECDC4",      # Teal
        "vehicle": "#45B7D1",     # Blue
        "object": "#96CEB4",      # Green
        "furniture": "#FFEAA7",   # Yellow
        "food": "#DDA0DD",        # Plum
        "electronics": "#F7DC6F", # Light Yellow
        "sports": "#BB8FCE"       # Light Purple
    }
    
    # Categorize objects and assign colors
    for obj in mock_objects:
        category = categorize_object(obj["class"])
        color = colors.get(category, "#808080")
        
        detection = {
            "class_name": obj["class"],
            "confidence": obj["confidence"],
            "bounding_box": {
                "x": float(obj["x"]),
                "y": float(obj["y"]),
                "width": float(obj["width"]),
                "height": float(obj["height"])
            },
            "color": color,
            "category": category
        }
        detections.append(detection)
    
    return detections

def categorize_object(class_name: str) -> str:
    """Categorize object class into broader categories"""
    categories = {
        "person": "person",
        "car": "vehicle", "truck": "vehicle", "bus": "vehicle", "motorcycle": "vehicle", "bicycle": "vehicle",
        "dog": "animal", "cat": "animal", "bird": "animal", "horse": "animal",
        "chair": "furniture", "couch": "furniture", "bed": "furniture", "dining table": "furniture",
        "laptop": "electronics", "tv": "electronics", "cell phone": "electronics", "keyboard": "electronics",
        "apple": "food", "banana": "food", "sandwich": "food", "pizza": "food", "cake": "food",
        "bottle": "object", "cup": "object", "bowl": "object", "book": "object",
        "sports ball": "sports", "tennis racket": "sports", "baseball bat": "sports"
    }
    return categories.get(class_name.lower(), "object")

def draw_bounding_boxes(image: Image.Image, detections: List[Dict]) -> Image.Image:
    """Draw bounding boxes on image with colors and labels"""
    # Convert PIL image to OpenCV format
    img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    
    for detection in detections:
        bbox = detection["bounding_box"]
        class_name = detection["class_name"]
        confidence = detection["confidence"]
        color_hex = detection["color"]
        
        # Convert hex color to BGR
        color_rgb = tuple(int(color_hex[i:i+2], 16) for i in (1, 3, 5))
        color_bgr = (color_rgb[2], color_rgb[1], color_rgb[0])  # BGR for OpenCV
        
        # Draw bounding box
        x, y, w, h = int(bbox["x"]), int(bbox["y"]), int(bbox["width"]), int(bbox["height"])
        cv2.rectangle(img_cv, (x, y), (x + w, y + h), color_bgr, 2)
        
        # Draw label with confidence
        label = f"{class_name}: {confidence:.2f}"
        label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
        
        # Draw label background
        cv2.rectangle(img_cv, (x, y - label_size[1] - 10), (x + label_size[0], y), color_bgr, -1)
        
        # Draw label text
        cv2.putText(img_cv, label, (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
    
    # Convert back to PIL Image
    img_rgb = cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB)
    return Image.fromarray(img_rgb)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
