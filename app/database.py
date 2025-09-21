import os
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

# MongoDB configuration
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017/contactdb")
DATABASE_NAME = "contactdb"
COLLECTION_NAME = "contacts"

# Async MongoDB client for FastAPI
class DatabaseManager:
    client: AsyncIOMotorClient = None
    database = None

db_manager = DatabaseManager()

async def connect_to_mongo():
    """Create database connection"""
    db_manager.client = AsyncIOMotorClient(MONGODB_URL)
    db_manager.database = db_manager.client[DATABASE_NAME]
    print(f"Connected to MongoDB at {MONGODB_URL}")

async def close_mongo_connection():
    """Close database connection"""
    if db_manager.client:
        db_manager.client.close()
        print("Disconnected from MongoDB")

def get_database():
    """Get database instance"""
    return db_manager.database
