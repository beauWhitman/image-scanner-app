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

print('Image Scanning API database initialized successfully!');
db.users.createIndex({ "email": 1 }, { unique: true });
db.users.createIndex({ "created_at": -1 });
db.users.createIndex({ "role": 1 });
db.users.createIndex({ "is_active": 1 });

// API Keys collection indexes
db.api_keys.createIndex({ "user_id": 1 });
db.api_keys.createIndex({ "key_hash": 1 }, { unique: true });
db.api_keys.createIndex({ "is_active": 1 });
db.api_keys.createIndex({ "created_at": -1 });

// Insert a default admin user
// Password is "AdminPass123!" hashed with bcrypt
db.users.insertOne({
    username: "admin",
    email: "admin@example.com",
    full_name: "System Administrator",
    hashed_password: "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj96sAOVF.Sw", // AdminPass123!
    role: "admin",
    is_active: true,
    is_verified: true,
    created_at: new Date(),
    login_count: 0
});

// Insert some sample contacts for testing
db.contacts.insertMany([
    {
        name: "John Doe",
        email: "john.doe@example.com",
        phone: "+1-555-0123",
        created_at: new Date()
    },
    {
        name: "Jane Smith",
        email: "jane.smith@example.com",
        phone: "+1-555-0456",
        created_at: new Date()
    },
    {
        name: "Bob Johnson",
        email: "bob.johnson@example.com",
        phone: "+1-555-0789",
        created_at: new Date()
    }
]);

print("✅ Database initialized successfully!");
print("📁 Collections created: contacts, users, api_keys");
print("🔍 Indexes created for optimal performance");
print("👤 Default admin user created:");
print("   Username: admin");
print("   Password: AdminPass123!");
print("   Email: admin@example.com");
print("📞 Sample contacts inserted");
print("🚀 Ready for FastAPI application!");
