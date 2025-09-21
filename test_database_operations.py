#!/usr/bin/env python3
"""
Test script to demonstrate the database operations module
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_database_operations():
    """Test all database operation endpoints"""
    print("🗄️  Testing Database Operations Module...")
    print("=" * 50)
    
    # 1. Test database statistics
    print("📊 Database Statistics:")
    try:
        response = requests.get(f"{BASE_URL}/stats")
        if response.status_code == 200:
            stats = response.json()
            print(f"   Total scans: {stats['total_scans']}")
            print(f"   Average processing time: {stats['average_processing_time']}s")
            print(f"   Total detections: {stats['total_detections']}")
            print(f"   Database: {stats['database_name']}")
            print(f"   Collection: {stats['collection_name']}")
        else:
            print(f"   ❌ Failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print()
    
    # 2. Test recent scans
    print("📋 Recent Scans:")
    try:
        response = requests.get(f"{BASE_URL}/scans/recent?limit=3")
        if response.status_code == 200:
            scans = response.json()
            print(f"   Found {len(scans)} recent scans:")
            for i, scan in enumerate(scans, 1):
                print(f"   {i}. {scan['filename']} - {scan['detection_count']} detections")
                print(f"      ID: {scan['id']}")
                print(f"      Time: {scan['processing_time_seconds']}s")
                print(f"      Models: {', '.join(scan['models_used'])}")
        else:
            print(f"   ❌ Failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print()
    
    # 3. Test all scans
    print("📚 All Scans:")
    try:
        response = requests.get(f"{BASE_URL}/scans")
        if response.status_code == 200:
            scans = response.json()
            print(f"   Total scans in database: {len(scans)}")
            if scans:
                latest_scan = scans[0]
                print(f"   Latest scan: {latest_scan['filename']}")
                print(f"   Detections: {len(latest_scan['detections'])}")
        else:
            print(f"   ❌ Failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print()
    
    # 4. Test specific scan by ID
    print("🔍 Specific Scan by ID:")
    try:
        # First get a scan ID from recent scans
        response = requests.get(f"{BASE_URL}/scans/recent?limit=1")
        if response.status_code == 200:
            scans = response.json()
            if scans:
                scan_id = scans[0]['id']
                print(f"   Testing with scan ID: {scan_id}")
                
                # Get the specific scan
                response = requests.get(f"{BASE_URL}/scans/{scan_id}")
                if response.status_code == 200:
                    scan = response.json()
                    print(f"   ✅ Retrieved: {scan['filename']}")
                    print(f"   Image size: {scan['image_info']['width']}x{scan['image_info']['height']}")
                    print(f"   Detections: {len(scan['detections'])}")
                    
                    # Show detection details
                    for i, detection in enumerate(scan['detections'][:2], 1):
                        if detection['type'] == 'object':
                            print(f"   Detection {i}: Object '{detection['class_name']}' ({detection['confidence']:.2f})")
                        elif detection['type'] == 'text':
                            print(f"   Detection {i}: Text '{detection['text']}' ({detection['confidence']:.2f})")
                else:
                    print(f"   ❌ Failed to get scan: {response.status_code}")
            else:
                print("   ⚠️ No scans available to test")
        else:
            print(f"   ❌ Failed to get recent scans: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print()
    print("🎉 Database operations test completed!")

if __name__ == "__main__":
    test_database_operations()
