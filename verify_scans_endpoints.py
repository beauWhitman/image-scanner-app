#!/usr/bin/env python3
"""
Quick verification that all requested /scans endpoints are implemented
This script checks the source code for the required endpoints
"""

import re

def check_endpoints_in_file(filename):
    """Check if all required endpoints are present in the file"""
    print(f"🔍 CHECKING ENDPOINTS IN: {filename}")
    print("=" * 60)
    
    try:
        with open(filename, 'r') as f:
            content = f.read()
        
        # Define required endpoints
        required_endpoints = [
            (r'@app\.get\("/scans".*response_model=List\[ImageScanResult\]', 'GET /scans'),
            (r'@app\.get\("/scans/\{scan_id\}".*response_model=ImageScanResult', 'GET /scans/{scan_id}'),
            (r'@app\.get\("/scans/recent"\)', 'GET /scans/recent')
        ]
        
        results = []
        for pattern, name in required_endpoints:
            matches = re.search(pattern, content, re.MULTILINE | re.DOTALL)
            if matches:
                line_num = content[:matches.start()].count('\n') + 1
                results.append((name, True, line_num))
                print(f"   ✅ {name:<25} Found at line {line_num}")
            else:
                results.append((name, False, None))
                print(f"   ❌ {name:<25} NOT FOUND")
        
        # Check function implementations
        print(f"\n🔧 CHECKING FUNCTION IMPLEMENTATIONS:")
        functions = [
            ('async def get_all_scans', 'get_all_scans() function'),
            ('async def get_scan_by_id', 'get_scan_by_id() function'),
            ('async def get_recent_scans', 'get_recent_scans() function')
        ]
        
        for pattern, name in functions:
            if pattern in content:
                line_num = content[:content.find(pattern)].count('\n') + 1
                print(f"   ✅ {name:<30} Found at line {line_num}")
            else:
                print(f"   ❌ {name:<30} NOT FOUND")
        
        # Summary
        all_found = all(result[1] for result in results)
        print(f"\n📊 SUMMARY:")
        print(f"   Total endpoints checked: {len(required_endpoints)}")
        print(f"   Endpoints found: {sum(1 for r in results if r[1])}")
        print(f"   Status: {'✅ ALL ENDPOINTS IMPLEMENTED' if all_found else '❌ MISSING ENDPOINTS'}")
        
        return all_found
        
    except FileNotFoundError:
        print(f"❌ File not found: {filename}")
        return False
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return False

def show_api_summary():
    """Show summary of all available endpoints"""
    print(f"\n🌐 COMPLETE API ENDPOINT SUMMARY:")
    print("=" * 60)
    
    endpoints = [
        ("Health & Config", [
            "GET /health - Health check",
            "GET /config - Configuration info",
            "GET / - Welcome message"
        ]),
        ("Contact Management", [
            "GET /contacts - List all contacts",
            "GET /contacts/{id} - Get specific contact",
            "POST /contacts - Create new contact",
            "PUT /contacts/{id} - Update contact",
            "DELETE /contacts/{id} - Delete contact"
        ]),
        ("ML & Image Scanning", [
            "GET /ml/status - ML service status",
            "POST /scan-image - Scan image with ML"
        ]),
        ("Scan Results (Original)", [
            "GET /scan-results - Get all scan results",
            "GET /scan-results/{id} - Get specific scan result"
        ]),
        ("Scan Results (NEW /scans)", [
            "GET /scans - Get all scans from MongoDB",
            "GET /scans/{scan_id} - Get specific scan by ID",
            "GET /scans/recent - Get recent scans for dashboard"
        ])
    ]
    
    for category, endpoint_list in endpoints:
        print(f"\n📁 {category}:")
        for endpoint in endpoint_list:
            print(f"   • {endpoint}")
    
    print(f"\n🎯 TOTAL ENDPOINTS: ~{sum(len(eps) for _, eps in endpoints)}")

if __name__ == "__main__":
    print("🚀 ENDPOINT VERIFICATION TOOL")
    print("=" * 60)
    
    # Check if endpoints are implemented
    success = check_endpoints_in_file("/Users/beauwhitman/Projects/apitest/app/main.py")
    
    # Show complete API summary
    show_api_summary()
    
    print(f"\n" + "=" * 60)
    if success:
        print("🎉 SUCCESS: All requested /scans endpoints are implemented!")
        print("📋 NEXT STEPS:")
        print("   1. Start Docker: docker-compose up -d")
        print("   2. Test endpoints: curl http://localhost:8000/scans")
        print("   3. View docs: http://localhost:8000/docs")
    else:
        print("⚠️  Some endpoints may be missing. Check implementation.")
    print("=" * 60)
