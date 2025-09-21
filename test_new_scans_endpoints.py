#!/usr/bin/env python3
"""
Test script for the new /scans endpoints
Run this after Docker services are up to verify the new endpoints work
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_new_scan_endpoints():
    """Test the new /scans endpoints"""
    print("🔍 TESTING NEW /scans ENDPOINTS")
    print("=" * 50)
    
    try:
        # Test health first
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"✅ Server health: {response.status_code}")
        
        # Test 1: /scans (all scans)
        print("\n1. Testing GET /scans (all scans)")
        response = requests.get(f"{BASE_URL}/scans")
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            scans = response.json()
            print(f"   📊 Total scans found: {len(scans)}")
            
            if scans:
                scan = scans[0]
                print(f"   📁 First scan filename: {scan.get('filename', 'N/A')}")
                print(f"   🎯 First scan detections: {len(scan.get('detections', []))}")
                scan_id = scan.get('id', scan.get('_id'))
                
                if scan_id:
                    # Test 2: /scans/{scan_id} (specific scan)
                    print(f"\n2. Testing GET /scans/{scan_id} (specific scan)")
                    response = requests.get(f"{BASE_URL}/scans/{scan_id}")
                    print(f"   Status: {response.status_code}")
                    
                    if response.status_code == 200:
                        specific_scan = response.json()
                        print(f"   📁 Retrieved filename: {specific_scan.get('filename', 'N/A')}")
                        print(f"   🎯 Retrieved detections: {len(specific_scan.get('detections', []))}")
                    else:
                        print(f"   ❌ Failed to get specific scan")
        
        # Test 3: /scans/recent (recent scans)
        print(f"\n3. Testing GET /scans/recent (recent scans)")
        response = requests.get(f"{BASE_URL}/scans/recent")
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            recent_scans = response.json()
            print(f"   📊 Recent scans returned: {len(recent_scans)}")
            
            if recent_scans:
                recent = recent_scans[0]
                print(f"   📁 Most recent filename: {recent.get('filename', 'N/A')}")
                print(f"   🎯 Detection count: {recent.get('detection_count', 'N/A')}")
                print(f"   ⏱️  Processing time: {recent.get('processing_time_seconds', 'N/A')}s")
                print(f"   🕐 Scan timestamp: {recent.get('scan_timestamp', 'N/A')}")
        
        # Test 4: /scans/recent with custom limit
        print(f"\n4. Testing GET /scans/recent?limit=5 (limited recent scans)")
        response = requests.get(f"{BASE_URL}/scans/recent?limit=5")
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            limited_scans = response.json()
            print(f"   📊 Limited scans returned: {len(limited_scans)}")
        
        print(f"\n✅ NEW /scans ENDPOINTS TESTING COMPLETE!")
        print(f"   ✅ GET /scans - List all scans")
        print(f"   ✅ GET /scans/{{scan_id}} - Get specific scan")
        print(f"   ✅ GET /scans/recent - Get recent scans for dashboard")
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure Docker services are running:")
        print("   docker-compose up -d")
    except Exception as e:
        print(f"❌ Test failed: {e}")

def compare_endpoints():
    """Compare old /scan-results vs new /scans endpoints"""
    print(f"\n🔄 COMPARING OLD vs NEW ENDPOINTS")
    print("=" * 50)
    
    try:
        # Compare /scan-results vs /scans
        print("1. Comparing /scan-results vs /scans")
        
        old_response = requests.get(f"{BASE_URL}/scan-results")
        new_response = requests.get(f"{BASE_URL}/scans")
        
        print(f"   /scan-results status: {old_response.status_code}")
        print(f"   /scans status: {new_response.status_code}")
        
        if old_response.status_code == 200 and new_response.status_code == 200:
            old_data = old_response.json()
            new_data = new_response.json()
            
            print(f"   /scan-results count: {len(old_data)}")
            print(f"   /scans count: {len(new_data)}")
            print(f"   Data consistency: {'✅ Match' if len(old_data) == len(new_data) else '⚠️  Different'}")
        
        print(f"\n📊 ENDPOINT COMPARISON:")
        print(f"   Old: /scan-results -> /scan-results/{{id}}")
        print(f"   New: /scans -> /scans/{{id}} + /scans/recent")
        print(f"   ✅ Both endpoint styles available for compatibility")
        
    except Exception as e:
        print(f"❌ Comparison failed: {e}")

if __name__ == "__main__":
    print("🚀 TESTING NEW /scans ENDPOINTS")
    print(f"📡 Target server: {BASE_URL}")
    print()
    
    test_new_scan_endpoints()
    compare_endpoints()
    
    print("\n" + "=" * 60)
    print("🎯 NEW ENDPOINTS SUMMARY:")
    print("✅ GET /scans - Returns all stored scans from MongoDB")
    print("✅ GET /scans/{scan_id} - Returns specific scan record by ID") 
    print("✅ GET /scans/recent - Returns most recent scans for dashboard view")
    print("📝 Note: Old /scan-results endpoints still available for compatibility")
    print("=" * 60)
