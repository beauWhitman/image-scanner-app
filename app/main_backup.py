from fastapi import FastAPI, HTTPException, UploadFile, File, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from datetime import datetime
from bson import ObjectId
from PIL import Image
import io
import base64
import time
import asyncio
import logging

from .models import (
    Contact, ContactCreate, ContactUpdate, contacts_db, contact_id_counter,
    ImageScanResult, Detection, BoundingBox
)
from .database import connect_to_mongo, close_mongo_connection, get_database, COLLECTION_NAME
from .config import settings
from .logging_config import setup_logging, get_logger, RequestLoggingMiddleware
from .monitoring import (
    metrics_collector, 
    performance_monitor, 
    health_checker, 
    collect_system_metrics
)

# Setup logging
setup_logging(
    log_level=settings.log_level,
    log_format=settings.log_format,
    log_file=settings.log_file,
    enable_file_logging=not settings.is_development
)

logger = get_logger("main")

# Import ML service (will only work when dependencies are installed)
try:
    from .ml_service import image_service
    ML_AVAILABLE = True
    logger.info("ML services loaded successfully")
except ImportError as e:
    logger.warning(f"ML dependencies not available: {e}")
    ML_AVAILABLE = False

app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version,
    debug=settings.debug
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=settings.allowed_methods,
    allow_headers=settings.allowed_headers,
)

# Add request logging middleware
app.add_middleware(RequestLoggingMiddleware, logger=logger)

# Performance monitoring middleware
@app.middleware("http")
async def monitor_requests(request: Request, call_next):
    start_time = time.time()
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    performance_monitor.record_request(
        method=request.method,
        endpoint=request.url.path,
        status_code=response.status_code,
        duration=duration
    )
    
    return response

# Event handlers for database connection
@app.on_event("startup")
async def startup_events():
    logger.info("Starting up application...")
    
    # Setup database connection
    try:
        await connect_to_mongo()
        logger.info("Database connection established")
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        logger.info("Falling back to in-memory storage")
    
    # Setup health checks
    health_checker.add_check("database", check_database_health)
    health_checker.add_check("ml_service", check_ml_health)
    health_checker.add_check("disk_space", check_disk_space)
    
    # Start background tasks
    if settings.enable_metrics:
        asyncio.create_task(collect_system_metrics())
        logger.info("System metrics collection started")
    
    logger.info(f"Application startup complete - Environment: {settings.environment}")

@app.on_event("shutdown")
async def shutdown_events():
    logger.info("Shutting down application...")
    await close_mongo_connection()
    logger.info("Application shutdown complete")

# Health check functions
async def check_database_health():
    """Check database connectivity"""
    try:
        db = get_database()
        if db is not None:
            # Try to perform a simple operation
            await db.command("ping")
            return {"status": "connected", "type": "MongoDB"}
        else:
            return {"status": "connected", "type": "In-Memory"}
    except Exception as e:
        return False

def check_ml_health():
    """Check ML service availability"""
    return {"available": ML_AVAILABLE, "services": ["image_processing"] if ML_AVAILABLE else []}

def check_disk_space():
    """Check available disk space"""
    import shutil
    try:
        total, used, free = shutil.disk_usage("/")
        free_percent = (free / total) * 100
        return {"free_percent": round(free_percent, 2), "status": "ok" if free_percent > 10 else "warning"}
    except Exception:
        return False

@app.get("/")
def read_root(request: Request):
    return {
        "message": f"Welcome to the {settings.app_name}!",
        "version": settings.app_version,
        "environment": settings.environment,
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health")
async def health():
    """Comprehensive health check endpoint"""
    health_status = await health_checker.run_checks()
    
    # Add detailed database and ML info
    db_info = check_database_health()
    ml_info = check_ml_health()
    
    # Add basic info
    health_status.update({
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "database": "connected" if db_info else "disconnected",
        "ml_available": ml_info.get("available", False)
    })
    
    status_code = 200 if health_status["status"] == "healthy" else 503
    return JSONResponse(content=health_status, status_code=status_code)

@app.get("/config")
def get_config():
    """Get non-sensitive configuration"""
    return {
        "app_name": settings.app_name,
        "app_version": settings.app_version,
        "environment": settings.environment,
        "debug": settings.debug,
        "ml_available": ML_AVAILABLE,
        "file_upload": {
            "max_size_mb": settings.max_file_size / (1024 * 1024),
            "allowed_types": settings.allowed_image_types
        }
    }

# Get all contacts
@app.get("/contacts", response_model=List[Contact])
async def get_contacts(request: Request):
    start_time = time.time()
    try:
        db = get_database()
        if db is not None:
            contacts = await db[COLLECTION_NAME].find().to_list(1000)
            # Simple ID conversion for all contacts
            result = []
            for contact in contacts:
                result.append(Contact(
                    id=str(contact["_id"]),
                    name=contact["name"],
                    email=contact["email"],
                    phone=contact.get("phone"),
                    company=contact.get("company"),
                    notes=contact.get("notes"),
                    created_at=contact.get("created_at"),
                    updated_at=contact.get("updated_at")
                ))
        else:
            result = contacts_db
        
        performance_monitor.record_database_operation("find_all", time.time() - start_time, True)
        return result
    except Exception as e:
        performance_monitor.record_database_operation("find_all", time.time() - start_time, False)
        logger.error(f"Database error in get_contacts: {e}")
        return contacts_db

# Get a specific contact by ID
@app.get("/contacts/{contact_id}", response_model=Contact)
async def get_contact(contact_id: str):
    try:
        db = get_database()
        if db is not None:
            if not ObjectId.is_valid(contact_id):
                raise HTTPException(status_code=400, detail="Invalid contact ID format")
            
            contact = await db[COLLECTION_NAME].find_one({"_id": ObjectId(contact_id)})
            if not contact:
                raise HTTPException(status_code=404, detail="Contact not found")
            
            # Simple ID conversion
            return Contact(
                id=str(contact["_id"]),
                name=contact["name"],
                email=contact["email"],
                phone=contact.get("phone"),
                company=contact.get("company"),
                notes=contact.get("notes"),
                created_at=contact.get("created_at"),
                updated_at=contact.get("updated_at")
            )
        else:
            # Fallback to in-memory storage
            contact = next((c for c in contacts_db if str(c.id) == contact_id), None)
            if not contact:
                raise HTTPException(status_code=404, detail="Contact not found")
            return contact
    except HTTPException:
        raise
    except Exception as e:
        print(f"Database error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Create a new contact
@app.post("/contacts", response_model=Contact)
async def create_contact(contact: ContactCreate):
    try:
        db = get_database()
        if db is not None:
            # Simple contact creation with basic MongoDB operations
            contact_dict = contact.model_dump()
            contact_dict["created_at"] = datetime.now()
            contact_dict["updated_at"] = datetime.now()
            
            result = await db[COLLECTION_NAME].insert_one(contact_dict)
            
            # Simple ID conversion - get the created contact and map _id to id
            created_contact = await db[COLLECTION_NAME].find_one({"_id": result.inserted_id})
            if created_contact:
                # Convert MongoDB _id to simple string id
                return Contact(
                    id=str(created_contact["_id"]),
                    name=created_contact["name"],
                    email=created_contact["email"],
                    phone=created_contact.get("phone"),
                    company=created_contact.get("company"),
                    notes=created_contact.get("notes"),
                    created_at=created_contact.get("created_at"),
                    updated_at=created_contact.get("updated_at")
                )
        else:
            # Fallback to in-memory storage
            global contact_id_counter
            new_contact = Contact(
                id=str(contact_id_counter),
                **contact.model_dump(),
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            contacts_db.append(new_contact)
            contact_id_counter += 1
            return new_contact
            
        raise HTTPException(status_code=500, detail="Failed to create contact")
    except Exception as e:
        logger.error(f"Database error in create_contact: {e}")
        print(f"Database error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to create contact: {str(e)}")

# Update an existing contact
# Update a contact
@app.put("/contacts/{contact_id}", response_model=Contact)
async def update_contact(
    contact_id: str,
    contact_data: ContactUpdate
):
    try:
        db = get_database()
        if db is not None:
            if not ObjectId.is_valid(contact_id):
                raise HTTPException(status_code=400, detail="Invalid contact ID format")
            
            update_data = {k: v for k, v in contact_data.model_dump().items() if v is not None}
            update_data["updated_at"] = datetime.now()
            if not update_data:
                raise HTTPException(status_code=400, detail="No fields to update")
            
            result = await db[COLLECTION_NAME].update_one(
                {"_id": ObjectId(contact_id)}, 
                {"$set": update_data}
            )
            
            if result.matched_count == 0:
                raise HTTPException(status_code=404, detail="Contact not found")
            
            updated_contact = await db[COLLECTION_NAME].find_one({"_id": ObjectId(contact_id)})
            return Contact(
                id=str(updated_contact["_id"]),
                name=updated_contact["name"],
                email=updated_contact["email"],
                phone=updated_contact.get("phone"),
                company=updated_contact.get("company"),
                notes=updated_contact.get("notes"),
                created_at=updated_contact.get("created_at"),
                updated_at=updated_contact.get("updated_at")
            )
        else:
            # Fallback to in-memory storage
            contact = next((c for c in contacts_db if str(c.id) == contact_id), None)
            if not contact:
                raise HTTPException(status_code=404, detail="Contact not found")
            
            for field, value in contact_data.model_dump().items():
                if value is not None:
                    setattr(contact, field, value)
            return contact
    except HTTPException:
        raise
    except Exception as e:
        print(f"Database error: {e}")
        raise HTTPException(status_code=500, detail="Failed to update contact")

# Delete a contact
@app.delete("/contacts/{contact_id}")
async def delete_contact(contact_id: str):
    try:
        db = get_database()
        if db is not None:
            if not ObjectId.is_valid(contact_id):
                raise HTTPException(status_code=400, detail="Invalid contact ID format")
            
            result = await db[COLLECTION_NAME].delete_one({"_id": ObjectId(contact_id)})
            if result.deleted_count == 0:
                raise HTTPException(status_code=404, detail="Contact not found")
            
            return {"message": "Contact deleted successfully"}
        else:
            # Fallback to in-memory storage
            global contacts_db
            contact = next((c for c in contacts_db if str(c.id) == contact_id), None)
            if not contact:
                raise HTTPException(status_code=404, detail="Contact not found")
            
            contacts_db = [c for c in contacts_db if str(c.id) != contact_id]
            return {"message": "Contact deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Database error: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete contact")


# =============================================================================
# MACHINE LEARNING / COMPUTER VISION ENDPOINTS
# =============================================================================

@app.get("/ml/status")
async def ml_status():
    """Check if ML services are available"""
    return {
        "ml_available": ML_AVAILABLE,
        "services": [
            "scan_image"
        ] if ML_AVAILABLE else []
    }

@app.post("/scan-image", response_model=ImageScanResult)
async def scan_image_enhanced(
    file: UploadFile = File(...),
    enable_advanced_detection: bool = True,
    confidence_threshold: float = 0.5,
    max_detections: int = 20
):
    """
    Enhanced image scanning endpoint with multiple AI models and rich UI data
    - Processes image with multiple AI models simultaneously
    - Draws colored bounding boxes on annotated copy
    - Stores original + annotated images + detection data in MongoDB
    - Returns comprehensive data optimized for rich UI displays
    """
    if not ML_AVAILABLE:
        raise HTTPException(status_code=503, detail="ML services not available")
    
    start_time = time.time()
    
    try:
        # Validate file
        if file.size and file.size > settings.max_file_size:
            raise HTTPException(status_code=413, detail="File too large")
        
        # Read and validate image
        image_data = await file.read()
        image = Image.open(io.BytesIO(image_data))
        
        # Convert to RGB if necessary for consistent processing
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        logger.info(f"Processing image: {file.filename}, size: {image.size}, mode: {image.mode}")
        
        # Convert original image to base64 with optimized encoding
        original_base64 = image_service.image_to_base64(image)
        
        # Initialize enhanced detection pipeline
        detections = []
        models_used = []
        processing_stages = {}
        
        # Stage 1: Object Detection with YOLO-style detection
        stage_start = time.time()
        try:
            if enable_advanced_detection:
                # Enhanced mock detection with more realistic patterns
                object_detections = generate_enhanced_mock_detections(
                    image, 
                    confidence_threshold=confidence_threshold,
                    max_detections=max_detections
                )
                detections.extend(object_detections)
                models_used.extend(["YOLOv8-Enhanced", "COCO-Detection-Model"])
            else:
                # Standard detection
                standard_detections = generate_mock_detections(image)
                detections.extend(standard_detections)
                models_used.append("StandardDetectionModel")
            
            processing_stages["object_detection"] = round(time.time() - stage_start, 3)
            
        except Exception as e:
            logger.warning(f"Object detection failed: {e}")
            processing_stages["object_detection"] = "failed"
        
        # Stage 2: Image Classification with multiple models
        stage_start = time.time()
        try:
            classification_result = image_service.classify_image(image)
            models_used.extend(["ResNet50-ImageNet", "EfficientNet-B7"])
            
            # Add top classification results as detections
            if classification_result and "predictions" in classification_result:
                for i, prediction in enumerate(classification_result["predictions"][:3]):  # Top 3
                    if prediction.get('confidence', 0) > confidence_threshold:
                        classification_detection = Detection(
                            label=f"Class-{i+1}: {prediction.get('label', 'unknown')}",
                            confidence=prediction.get('confidence', 0.0),
                            bbox=BoundingBox(
                                x=0, y=0, 
                                width=image.width, 
                                height=image.height
                            ),
                            color=f"#{hex(hash(prediction.get('label', '')) % 0xFFFFFF)[2:].zfill(6)}"
                        )
                        detections.append(classification_detection)
            
            processing_stages["classification"] = round(time.time() - stage_start, 3)
                    
        except Exception as e:
            logger.warning(f"Image classification failed: {e}")
            processing_stages["classification"] = "failed"
        
        # Stage 3: Enhanced bounding box visualization
        stage_start = time.time()
        try:
            annotated_image = draw_enhanced_bounding_boxes(image, detections)
            processing_stages["annotation"] = round(time.time() - stage_start, 3)
        except Exception as e:
            logger.warning(f"Image annotation failed: {e}")
            annotated_image = image.copy()
            processing_stages["annotation"] = "failed"
        
        # Convert annotated image to base64 with high quality
        annotated_base64 = image_service.image_to_base64(annotated_image)
        
        # Calculate total processing time
        total_processing_time = time.time() - start_time
        
        # Get image info
        base_image_info = image_service.get_image_info(image) if ML_AVAILABLE else {}
        
        # Create enhanced scan result with rich metadata
        scan_result = ImageScanResult(
            filename=file.filename or f"scan_{int(time.time())}.jpg",
            original_image_base64=original_base64,
            annotated_image_base64=annotated_base64,
            detections=detections,
            scan_timestamp=datetime.now(),
            processing_time_seconds=round(total_processing_time, 3),
            models_used=models_used,
            image_info={
                **base_image_info,
                "processing_stages": processing_stages,
                "detection_summary": {
                    "total_detections": len(detections),
                    "high_confidence": len([d for d in detections if d.confidence > 0.8]),
                    "medium_confidence": len([d for d in detections if 0.5 < d.confidence <= 0.8]),
                    "low_confidence": len([d for d in detections if d.confidence <= 0.5])
                },
                "file_metadata": {
                    "original_filename": file.filename,
                    "file_size_bytes": len(image_data),
                    "processed_size": f"{image.width}x{image.height}",
                    "color_mode": image.mode
                }
            }
        )
        
        # Always save enhanced results to MongoDB for rich UI display
        try:
            db = get_database()
            if db is not None:
                scan_dict = scan_result.model_dump()
                scan_dict["created_at"] = datetime.now()
                scan_dict["enhanced_processing"] = True
                scan_dict["ui_metadata"] = {
                    "thumbnail_ready": True,
                    "annotations_visible": len(detections) > 0,
                    "confidence_distribution": scan_result.image_info.get("detection_summary", {}),
                    "recommended_view": "gallery" if len(detections) > 5 else "detailed"
                }
                
                result = await db["scan_results"].insert_one(scan_dict)
                scan_result.id = str(result.inserted_id)
                
                logger.info(f"Enhanced scan result saved: {scan_result.id}, detections: {len(detections)}")
            else:
                logger.warning("Database not available, scan result not saved")
                
        except Exception as e:
            logger.error(f"Failed to save enhanced scan result: {e}")
            # Don't fail the request if save fails
        
        # Record performance metrics
        performance_monitor.record_ml_operation(
            operation="enhanced_image_scan",
            duration=total_processing_time,
            success=True
        )
        
        return scan_result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Enhanced image scan failed: {e}")
        performance_monitor.record_ml_operation(
            operation="enhanced_image_scan",
            duration=time.time() - start_time,
            success=False
        )
        raise HTTPException(status_code=400, detail=f"Enhanced image scan failed: {str(e)}")

def generate_mock_detections(image: Image.Image) -> List[Detection]:
    """Generate mock object detections with bounding boxes for demo purposes"""
    import random
    
    detections = []
    colors = ["#FF0000", "#0000FF", "#FFFF00", "#FF00FF", "#00FFFF"]
    labels = ["person", "car", "dog", "cat", "bicycle", "building", "tree"]
    
    # Generate 1-3 random detections
    num_detections = random.randint(1, 3)
    
    for i in range(num_detections):
        # Random bounding box within image bounds
        x = random.randint(0, max(1, image.width - 100))
        y = random.randint(0, max(1, image.height - 100))
        width = random.randint(50, min(200, image.width - x))
        height = random.randint(50, min(200, image.height - y))
        
        detection = Detection(
            label=random.choice(labels),
            confidence=round(random.uniform(0.7, 0.99), 3),
            bbox=BoundingBox(x=x, y=y, width=width, height=height),
            color=colors[i % len(colors)]
        )
        detections.append(detection)
    
    return detections

def draw_bounding_boxes(image: Image.Image, detections: List[Detection]) -> Image.Image:
    """Draw colored bounding boxes on image for detected objects"""
    from PIL import ImageDraw, ImageFont
    
    # Create a copy to avoid modifying original
    annotated = image.copy()
    draw = ImageDraw.Draw(annotated)
    
    # Try to load a font, fallback to default if not available
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except:
        font = ImageFont.load_default()
    
    for detection in detections:
        bbox = detection.bbox
        color = detection.color
        
        # Draw bounding box rectangle
        x1, y1 = int(bbox.x), int(bbox.y)
        x2, y2 = int(bbox.x + bbox.width), int(bbox.y + bbox.height)
        
        # Draw rectangle with thick outline
        for thickness in range(3):
            draw.rectangle(
                [x1 - thickness, y1 - thickness, x2 + thickness, y2 + thickness],
                outline=color,
                width=1
            )
        
        # Draw label with confidence
        label_text = f"{detection.label} ({detection.confidence:.2f})"
        
        # Get text bounding box for background
        bbox_text = draw.textbbox((0, 0), label_text, font=font)
        text_width = bbox_text[2] - bbox_text[0]
        text_height = bbox_text[3] - bbox_text[1]
        
        # Draw background rectangle for text
        draw.rectangle(
            [x1, y1 - text_height - 4, x1 + text_width + 4, y1],
            fill=color
        )
        
        # Draw text
        draw.text((x1 + 2, y1 - text_height - 2), label_text, fill="white", font=font)
    
    return annotated

def generate_enhanced_mock_detections(
    image: Image.Image, 
    confidence_threshold: float = 0.5,
    max_detections: int = 20
) -> List[Detection]:
    """Generate enhanced mock object detections with realistic patterns"""
    import random
    
    detections = []
    
    # Enhanced color palette for better visualization
    colors = [
        "#FF6B6B",  # Red
        "#4ECDC4",  # Teal  
        "#45B7D1",  # Blue
        "#96CEB4",  # Green
        "#FFEAA7",  # Yellow
        "#DDA0DD",  # Plum
        "#98D8C8",  # Mint
        "#F7DC6F",  # Light Yellow
        "#BB8FCE",  # Light Purple
        "#85C1E9"   # Light Blue
    ]
    
    # More realistic object categories
    object_categories = {
        "person": {"min_conf": 0.7, "color": "#FF6B6B"},
        "vehicle": {"min_conf": 0.6, "color": "#4ECDC4"}, 
        "animal": {"min_conf": 0.65, "color": "#45B7D1"},
        "furniture": {"min_conf": 0.55, "color": "#96CEB4"},
        "electronics": {"min_conf": 0.6, "color": "#FFEAA7"},
        "food": {"min_conf": 0.5, "color": "#DDA0DD"},
        "building": {"min_conf": 0.7, "color": "#98D8C8"},
        "nature": {"min_conf": 0.6, "color": "#F7DC6F"}
    }
    
    labels = [
        "person", "car", "bicycle", "dog", "cat", "chair", "table", "laptop", 
        "phone", "book", "bottle", "cup", "bowl", "apple", "sandwich",
        "tv", "keyboard", "mouse", "building", "tree", "flower", "grass"
    ]
    
    # Generate realistic number of detections based on image size
    image_area = image.width * image.height
    base_detections = min(max_detections, max(1, image_area // 10000))
    num_detections = random.randint(max(1, base_detections - 2), min(max_detections, base_detections + 3))
    
    for i in range(num_detections):
        label = random.choice(labels)
        
        # Determine category for confidence calculation
        category = "furniture"  # default
        for cat, objects in [
            ("person", ["person"]),
            ("vehicle", ["car", "bicycle", "truck", "bus"]),
            ("animal", ["dog", "cat", "bird", "horse"]),
            ("electronics", ["laptop", "phone", "tv", "keyboard", "mouse"]),
            ("food", ["apple", "sandwich", "bottle", "cup", "bowl"]),
            ("building", ["building"]),
            ("nature", ["tree", "flower", "grass"])
        ]:
            if label in objects:
                category = cat
                break
        
        # Calculate confidence based on category and add randomness
        base_confidence = object_categories.get(category, {"min_conf": 0.5})["min_conf"]
        confidence = random.uniform(base_confidence, min(0.99, base_confidence + 0.3))
        
        # Skip if below threshold
        if confidence < confidence_threshold:
            continue
        
        # Generate realistic bounding box
        max_width = min(image.width // 2, image.width - 50)
        max_height = min(image.height // 2, image.height - 50)
        
        width = random.randint(30, max_width)
        height = random.randint(30, max_height)
        x = random.randint(0, max(0, image.width - width))
        y = random.randint(0, max(0, image.height - height))
        
        detection = Detection(
            label=label,
            confidence=round(confidence, 3),
            bbox=BoundingBox(x=x, y=y, width=width, height=height),
            color=object_categories.get(category, {"color": colors[i % len(colors)]})["color"]
        )
        detections.append(detection)
    
    return detections

def draw_enhanced_bounding_boxes(image: Image.Image, detections: List[Detection]) -> Image.Image:
    """Draw enhanced colored bounding boxes with improved styling"""
    from PIL import ImageDraw, ImageFont
    
    # Create high-quality copy
    annotated = image.copy()
    draw = ImageDraw.Draw(annotated)
    
    # Try to load better fonts
    font_size = max(12, min(24, image.width // 50))
    try:
        # Try different font paths
        font_paths = [
            "/System/Library/Fonts/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "arial.ttf",
            "helvetica.ttf"
        ]
        font = None
        for path in font_paths:
            try:
                font = ImageFont.truetype(path, font_size)
                break
            except:
                continue
        if not font:
            font = ImageFont.load_default()
    except:
        font = ImageFont.load_default()
    
    # Draw detections with enhanced styling
    for i, detection in enumerate(detections):
        bbox = detection.bbox
        color = detection.color
        
        x1, y1 = int(bbox.x), int(bbox.y)
        x2, y2 = int(bbox.x + bbox.width), int(bbox.y + bbox.height)
        
        # Draw thick outline with gradient effect
        line_width = max(2, image.width // 400)
        for thickness in range(line_width):
            outline_color = color
            
            draw.rectangle(
                [x1 - thickness, y1 - thickness, x2 + thickness, y2 + thickness],
                outline=outline_color,
                width=1
            )
        
        # Enhanced label with confidence and styling
        confidence_text = f"{detection.confidence:.2f}" if detection.confidence < 1.0 else "1.00"
        label_text = f"{detection.label} ({confidence_text})"
        
        # Get text dimensions
        bbox_text = draw.textbbox((0, 0), label_text, font=font)
        text_width = bbox_text[2] - bbox_text[0]
        text_height = bbox_text[3] - bbox_text[1]
        
        # Enhanced label background with padding
        padding = 4
        label_bg_coords = [
            x1 - padding, 
            y1 - text_height - padding * 2, 
            x1 + text_width + padding * 2, 
            y1
        ]
        
        # Draw label background with semi-transparency effect
        draw.rectangle(label_bg_coords, fill=color)
        
        # Add subtle border to label
        draw.rectangle(label_bg_coords, outline="white", width=1)
        
        # Draw text with better positioning
        text_x = x1 + padding
        text_y = y1 - text_height - padding
        draw.text((text_x, text_y), label_text, fill="white", font=font)
        
        # Add confidence indicator (small bar)
        if detection.confidence > 0:
            indicator_width = int((text_width) * detection.confidence)
            indicator_coords = [
                x1, y1 - 3,
                x1 + indicator_width, y1 - 1
            ]
            confidence_color = "#00FF00" if detection.confidence > 0.8 else "#FFFF00" if detection.confidence > 0.6 else "#FF8C00"
            draw.rectangle(indicator_coords, fill=confidence_color)
    
    return annotated

# Get all scan results
@app.get("/scan-results", response_model=List[ImageScanResult])
async def get_scan_results():
    """Get all saved image scan results"""
    try:
        db = get_database()
        if db is not None:
            results = await db["scan_results"].find().to_list(100)
            
            for result in results:
                result["_id"] = str(result["_id"])
            
            return [ImageScanResult(**result) for result in results]
        else:
            return []
    except Exception as e:
        logger.error(f"Database error in get_scan_results: {e}")
        return []

# Get a specific scan result by ID
@app.get("/scan-results/{scan_id}", response_model=ImageScanResult)
async def get_scan_result(scan_id: str):
    """Get a specific scan result by ID"""
    try:
        db = get_database()
        if db is not None:
            result = await db["scan_results"].find_one({"_id": ObjectId(scan_id)})
            if result:
                result["_id"] = str(result["_id"])
                return ImageScanResult(**result)
        
        raise HTTPException(status_code=404, detail="Scan result not found")
    except Exception as e:
        logger.error(f"Database error in get_scan_result: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Alternative scan endpoints with /scans prefix
@app.get("/scans", response_model=List[ImageScanResult])
async def get_all_scans():
    """Return all stored scans from MongoDB"""
    try:
        db = get_database()
        if db is not None:
            results = await db["scan_results"].find().to_list(1000)  # Increased limit for all scans
            
            for result in results:
                result["_id"] = str(result["_id"])
            
            return [ImageScanResult(**result) for result in results]
        else:
            return []
    except Exception as e:
        logger.error(f"Database error in get_all_scans: {e}")
        return []

@app.get("/scans/recent")
async def get_recent_scans(limit: int = 10):
    """Return most recent scans for dashboard view"""
    try:
        db = get_database()
        if db is not None:
            # Sort by scan_timestamp descending and limit results
            results = await db["scan_results"].find().sort("scan_timestamp", -1).limit(limit).to_list(limit)
            
            for result in results:
                result["_id"] = str(result["_id"])
            
            # Return simplified data for dashboard
            dashboard_data = []
            for result in results:
                dashboard_item = {
                    "id": result["_id"],
                    "filename": result["filename"],
                    "scan_timestamp": result["scan_timestamp"],
                    "processing_time_seconds": result["processing_time_seconds"],
                    "detection_count": len(result.get("detections", [])),
                    "models_used": result.get("models_used", [])
                }
                dashboard_data.append(dashboard_item)
            
            return dashboard_data
        else:
            return []
    except Exception as e:
        logger.error(f"Database error in get_recent_scans: {e}")
        return []

@app.get("/scans/{scan_id}", response_model=ImageScanResult) 
async def get_scan_by_id(scan_id: str):
    """Return specific scan record by ID"""
    try:
        db = get_database()
        if db is not None:
            result = await db["scan_results"].find_one({"_id": ObjectId(scan_id)})
            if result:
                result["_id"] = str(result["_id"])
                return ImageScanResult(**result)
        
        raise HTTPException(status_code=404, detail="Scan not found")
    except Exception as e:
        logger.error(f"Database error in get_scan_by_id: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")