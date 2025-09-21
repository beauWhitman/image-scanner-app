// MongoDB initialization script for Image Scanning API
// This script runs when the MongoDB container starts for the first time

// Switch to the imagescans database
db = db.getSiblingDB('imagescans');

// Create collections for image scanning
db.createCollection('image_scans');
db.createCollection('scan_statistics');
db.createCollection('api_logs');

// Create indexes for better performance

// Image scans collection indexes
db.image_scans.createIndex({ "filename": 1 });
db.image_scans.createIndex({ "scan_timestamp": -1 });
db.image_scans.createIndex({ "processing_time_seconds": 1 });
db.image_scans.createIndex({ "models_used": 1 });

// Scan statistics collection indexes
db.scan_statistics.createIndex({ "date": -1 });
db.scan_statistics.createIndex({ "metric_type": 1 });

// API logs collection indexes  
db.api_logs.createIndex({ "timestamp": -1 });
db.api_logs.createIndex({ "endpoint": 1 });
db.api_logs.createIndex({ "status_code": 1 });

// Insert initial configuration document
db.scan_statistics.insertOne({
    "_id": "config",
    "api_version": "1.0.0",
    "database_initialized": new Date(),
    "supported_image_formats": ["jpg", "jpeg", "png", "bmp", "tiff"],
    "max_image_size_mb": 10,
    "ai_models": {
        "object_detection": "DETR-ResNet50",
        "text_recognition": "EasyOCR", 
        "image_classification": "ViT-Base-Patch16"
    }
});

print('🚀 Image Scanning API database initialized successfully!');
print('📁 Collections created: image_scans, scan_statistics, api_logs');
print('🔍 Indexes created for optimal performance');
print('🤖 AI models configured: DETR, EasyOCR, ViT');
print('✅ Ready for image scanning operations!');
