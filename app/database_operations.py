# MongoDB operations for image scan results only
from pymongo import MongoClient
import os
from datetime import datetime
from typing import List, Optional, Dict, Any
from bson import ObjectId
import logging

logger = logging.getLogger(__name__)

# Database configuration
MONGO_URL = os.getenv("MONGO_URL", "mongodb://mongo:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "imagescans")
SCANS_COLLECTION = "image_scans"

def get_database():
    """Get MongoDB database connection"""
    try:
        client = MongoClient(MONGO_URL)
        db = client[DATABASE_NAME]
        return db
    except Exception as e:
        logger.error(f"Failed to connect to database: {e}")
        return None

# Database collections for scan results only
def get_scans_collection():
    """Get the scans collection"""
    db = get_database()
    if db is not None:
        return db[SCANS_COLLECTION]
    return None

async def save_scan_to_db(scan_data: Dict[str, Any]) -> Optional[str]:
    """
    Save complete scan result to MongoDB
    
    Args:
        scan_data: Dictionary containing scan result data
        
    Returns:
        str: Inserted document ID if successful, None otherwise
    """
    try:
        collection = get_scans_collection()
        if collection is None:
            logger.error("Could not get scans collection")
            return None
        
        # Ensure timestamp is present
        if 'scan_timestamp' not in scan_data:
            scan_data['scan_timestamp'] = datetime.now()
        
        # Insert scan data
        result = collection.insert_one(scan_data)
        scan_id = str(result.inserted_id)
        
        logger.info(f"Scan saved to database with ID: {scan_id}")
        return scan_id
        
    except Exception as e:
        logger.error(f"Failed to save scan to database: {e}")
        return None

def get_all_scans_from_db() -> List[Dict[str, Any]]:
    """
    Retrieve all scan history from database
    
    Returns:
        List[Dict]: List of all scan results
    """
    try:
        collection = get_scans_collection()
        if collection is None:
            logger.error("Could not get scans collection")
            return []
        
        # Get all scans sorted by timestamp (newest first)
        scans = list(collection.find().sort("scan_timestamp", -1))
        
        # Convert ObjectId to string for JSON serialization
        for scan in scans:
            scan['id'] = str(scan['_id'])
            del scan['_id']
        
        logger.info(f"Retrieved {len(scans)} scans from database")
        return scans
        
    except Exception as e:
        logger.error(f"Failed to retrieve all scans: {e}")
        return []

def get_scan_by_id_from_db(scan_id: str) -> Optional[Dict[str, Any]]:
    """
    Get specific scan by ID from database
    
    Args:
        scan_id: MongoDB document ID
        
    Returns:
        Dict: Scan data if found, None otherwise
    """
    try:
        collection = get_scans_collection()
        if collection is None:
            logger.error("Could not get scans collection")
            return None
        
        # Convert string ID to ObjectId
        try:
            object_id = ObjectId(scan_id)
        except Exception:
            logger.error(f"Invalid scan ID format: {scan_id}")
            return None
        
        # Find scan by ID
        scan = collection.find_one({"_id": object_id})
        
        if scan:
            # Convert ObjectId to string
            scan['id'] = str(scan['_id'])
            del scan['_id']
            logger.info(f"Retrieved scan with ID: {scan_id}")
            return scan
        else:
            logger.warning(f"Scan not found with ID: {scan_id}")
            return None
            
    except Exception as e:
        logger.error(f"Failed to retrieve scan by ID {scan_id}: {e}")
        return None

def get_recent_scans_from_db(limit: int = 10) -> List[Dict[str, Any]]:
    """
    Get recent scans for dashboard display
    
    Args:
        limit: Maximum number of scans to return (default: 10)
        
    Returns:
        List[Dict]: List of recent scan results with simplified data
    """
    try:
        collection = get_scans_collection()
        if collection is None:
            logger.error("Could not get scans collection")
            return []
        
        # Get recent scans with only essential fields for dashboard
        pipeline = [
            {"$sort": {"scan_timestamp": -1}},
            {"$limit": limit},
            {"$project": {
                "_id": 1,
                "filename": 1,
                "scan_timestamp": 1,
                "processing_time_seconds": 1,
                "models_used": 1,
                "detection_count": {"$size": {"$ifNull": ["$detections", []]}},
                "image_info.width": 1,
                "image_info.height": 1
            }}
        ]
        
        scans = list(collection.aggregate(pipeline))
        
        # Convert ObjectId to string and flatten structure
        dashboard_scans = []
        for scan in scans:
            dashboard_scan = {
                "id": str(scan['_id']),
                "filename": scan.get('filename', 'unknown'),
                "scan_timestamp": scan.get('scan_timestamp'),
                "processing_time_seconds": scan.get('processing_time_seconds', 0.0),
                "detection_count": scan.get('detection_count', 0),
                "models_used": scan.get('models_used', [])
            }
            
            # Add image dimensions if available
            if 'image_info' in scan:
                dashboard_scan['width'] = scan['image_info'].get('width')
                dashboard_scan['height'] = scan['image_info'].get('height')
            
            dashboard_scans.append(dashboard_scan)
        
        logger.info(f"Retrieved {len(dashboard_scans)} recent scans for dashboard")
        return dashboard_scans
        
    except Exception as e:
        logger.error(f"Failed to retrieve recent scans: {e}")
        return []

def delete_scan_from_db(scan_id: str) -> bool:
    """
    Delete a scan result from database
    
    Args:
        scan_id: MongoDB document ID
        
    Returns:
        bool: True if deleted successfully, False otherwise
    """
    try:
        collection = get_scans_collection()
        if collection is None:
            logger.error("Could not get scans collection")
            return False
        
        # Convert string ID to ObjectId
        try:
            object_id = ObjectId(scan_id)
        except Exception:
            logger.error(f"Invalid scan ID format: {scan_id}")
            return False
        
        # Delete scan
        result = collection.delete_one({"_id": object_id})
        
        if result.deleted_count > 0:
            logger.info(f"Deleted scan with ID: {scan_id}")
            return True
        else:
            logger.warning(f"No scan found to delete with ID: {scan_id}")
            return False
            
    except Exception as e:
        logger.error(f"Failed to delete scan {scan_id}: {e}")
        return False

def get_scan_statistics() -> Dict[str, Any]:
    """
    Get database statistics for scans
    
    Returns:
        Dict: Statistics about scans in database
    """
    try:
        collection = get_scans_collection()
        if collection is None:
            logger.error("Could not get scans collection")
            return {}
        
        # Aggregation pipeline for statistics
        pipeline = [
            {
                "$group": {
                    "_id": None,
                    "total_scans": {"$sum": 1},
                    "avg_processing_time": {"$avg": "$processing_time_seconds"},
                    "total_detections": {"$sum": {"$size": {"$ifNull": ["$detections", []]}}},
                    "most_recent": {"$max": "$scan_timestamp"},
                    "oldest": {"$min": "$scan_timestamp"}
                }
            }
        ]
        
        result = list(collection.aggregate(pipeline))
        
        if result:
            stats = result[0]
            return {
                "total_scans": stats.get("total_scans", 0),
                "average_processing_time": round(stats.get("avg_processing_time", 0.0), 3),
                "total_detections": stats.get("total_detections", 0),
                "most_recent_scan": stats.get("most_recent"),
                "oldest_scan": stats.get("oldest"),
                "database_name": DATABASE_NAME,
                "collection_name": SCANS_COLLECTION
            }
        else:
            return {
                "total_scans": 0,
                "average_processing_time": 0.0,
                "total_detections": 0,
                "most_recent_scan": None,
                "oldest_scan": None,
                "database_name": DATABASE_NAME,
                "collection_name": SCANS_COLLECTION
            }
            
    except Exception as e:
        logger.error(f"Failed to get scan statistics: {e}")
        return {}

def clear_all_scans() -> bool:
    """
    Clear all scan results from database (use with caution!)
    
    Returns:
        bool: True if cleared successfully, False otherwise
    """
    try:
        collection = get_scans_collection()
        if collection is None:
            logger.error("Could not get scans collection")
            return False
        
        result = collection.delete_many({})
        deleted_count = result.deleted_count
        
        logger.warning(f"Cleared {deleted_count} scans from database")
        return True
        
    except Exception as e:
        logger.error(f"Failed to clear scans: {e}")
        return False
