import os
import ast
import re
import yaml

# Verification script to ensure only boss requirements exist
def verify_clean_backend():
    """
    Verify the backend contains ONLY what boss requested:
    ✅ Contact CRUD endpoints (GET, POST, PUT, DELETE /contacts)
    ✅ MongoDB integration 
    ✅ ML scan-image endpoint with object detection
    ✅ Docker compose with api + mongo
    ✅ Basic tests
    ❌ No authentication
    ❌ No extra ML endpoints
    ❌ No production monitoring
    """
    
    print("🔍 VERIFYING ONLY BOSS REQUIREMENTS EXIST...")
    print("=" * 50)
    
    # Check main.py has only required endpoints
    check_main_py_endpoints()
    
    # Check docker-compose.yml has only required services  
    check_docker_services()
    
    # Check requirements.txt has only essential dependencies
    check_requirements()
    
    # Check for unwanted files
    check_unwanted_files()
    
    print("✅ VERIFICATION COMPLETE!")

def check_main_py_endpoints():
    """Verify only required endpoints exist in main.py"""
    print("1. 📄 Checking main.py endpoints...")
    
    try:
        with open('app/main.py', 'r') as f:
            content = f.read()
        
        # Required endpoints
        required_endpoints = [
            r'@app\.get\("/"\)',           # Root endpoint
            r'@app\.get\("/health"\)',     # Health check
            r'@app\.get\("/contacts"',     # Get contacts
            r'@app\.get\("/contacts/{contact_id}"', # Get contact by ID
            r'@app\.post\("/contacts"',    # Create contact
            r'@app\.put\("/contacts/{contact_id}"', # Update contact
            r'@app\.delete\("/contacts/{contact_id}"', # Delete contact
        ]
        
        # ML endpoints (should be minimal)
        ml_endpoints = [
            r'@app\.post\("/ml/',          # ML endpoints
        ]
        
        # Authentication patterns (should NOT exist)
        forbidden_auth = [
            r'from.*auth',
            r'JWT',
            r'token',
            r'Depends.*get_current',
            r'@app\.post\("/auth',
            r'@app\.post\("/login',
            r'@app\.post\("/register',
        ]
        
        # Production monitoring patterns (should be minimal)
        excessive_monitoring = [
            r'prometheus',
            r'grafana',
            r'@app\.get\("/metrics"',
            r'rate_limit',
            r'SlowAPIMiddleware',
        ]
        
        print("   ✅ Required endpoints:")
        for pattern in required_endpoints:
            if re.search(pattern, content, re.IGNORECASE):
                print(f"      ✅ Found: {pattern}")
            else:
                print(f"      ❌ Missing: {pattern}")
        
        print("   🤖 ML endpoints:")
        ml_count = len(re.findall(r'@app\.(get|post|put|delete)\("/ml/', content))
        print(f"      Found {ml_count} ML endpoints")
        if ml_count > 5:
            print(f"      ⚠️  Too many ML endpoints ({ml_count}). Boss only wanted scan-image.")
        else:
            print(f"      ✅ Reasonable number of ML endpoints")
        
        print("   🚫 Checking for forbidden authentication:")
        auth_violations = []
        for pattern in forbidden_auth:
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                auth_violations.extend(matches)
        
        if auth_violations:
            print(f"      ❌ Found authentication code: {auth_violations}")
        else:
            print(f"      ✅ No authentication code found")
        
        print("   📊 Checking for excessive monitoring:")
        monitoring_violations = []
        for pattern in excessive_monitoring:
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                monitoring_violations.extend(matches)
        
        if monitoring_violations:
            print(f"      ⚠️  Found monitoring code: {monitoring_violations}")
        else:
            print(f"      ✅ No excessive monitoring found")
            
    except Exception as e:
        print(f"   ❌ Error checking main.py: {e}")

def check_docker_services():
    """Verify only required services in docker-compose.yml"""
    print("\n2. 🐳 Checking Docker services...")
    
    try:
        with open('docker-compose.yml', 'r') as f:
            docker_compose = yaml.safe_load(f)
        
        services = list(docker_compose.get('services', {}).keys())
        print(f"   Found services: {services}")
        
        # Required services
        required_services = ['app', 'mongo']
        optional_services = ['mongo-express']  # For development
        
        # Check required services exist
        for service in required_services:
            if service in services:
                print(f"   ✅ Required service found: {service}")
            else:
                print(f"   ❌ Missing required service: {service}")
        
        # Check for excessive services
        excessive_services = []
        for service in services:
            if service not in required_services + optional_services:
                excessive_services.append(service)
        
        if excessive_services:
            print(f"   ⚠️  Excessive services found: {excessive_services}")
        else:
            print(f"   ✅ No excessive services")
            
    except Exception as e:
        print(f"   ❌ Error checking docker-compose.yml: {e}")

def check_requirements():
    """Verify only essential dependencies in requirements.txt"""
    print("\n3. 📦 Checking requirements.txt...")
    
    try:
        with open('requirements.txt', 'r') as f:
            requirements = f.read().lower()
        
        # Essential dependencies
        essential_deps = [
            'fastapi',
            'uvicorn',
            'motor',      # MongoDB async driver
            'pymongo',    # MongoDB driver
            'pydantic',   # Data validation
            'python-multipart',  # File uploads
        ]
        
        # ML dependencies (reasonable)
        ml_deps = [
            'opencv',
            'pillow',
            'torch',
            'transformers',
            'numpy',
        ]
        
        # Forbidden authentication dependencies
        forbidden_auth_deps = [
            'pyjwt',
            'python-jose',
            'passlib',
            'bcrypt',
            'authlib',
        ]
        
        # Excessive monitoring dependencies
        excessive_monitoring_deps = [
            'prometheus',
            'grafana',
            'newrelic',
            'datadog',
            'sentry',
        ]
        
        print("   ✅ Essential dependencies:")
        for dep in essential_deps:
            if dep in requirements:
                print(f"      ✅ Found: {dep}")
            else:
                print(f"      ⚠️  Missing: {dep}")
        
        print("   🤖 ML dependencies:")
        for dep in ml_deps:
            if dep in requirements:
                print(f"      ✅ Found: {dep}")
        
        print("   🚫 Forbidden authentication dependencies:")
        auth_found = []
        for dep in forbidden_auth_deps:
            if dep in requirements:
                auth_found.append(dep)
        
        if auth_found:
            print(f"      ❌ Found forbidden auth deps: {auth_found}")
        else:
            print(f"      ✅ No forbidden auth dependencies")
        
        print("   📊 Excessive monitoring dependencies:")
        monitoring_found = []
        for dep in excessive_monitoring_deps:
            if dep in requirements:
                monitoring_found.append(dep)
        
        if monitoring_found:
            print(f"      ⚠️  Found monitoring deps: {monitoring_found}")
        else:
            print(f"      ✅ No excessive monitoring dependencies")
            
    except Exception as e:
        print(f"   ❌ Error checking requirements.txt: {e}")

def check_unwanted_files():
    """Check for files that shouldn't exist per boss requirements"""
    print("\n4. 📁 Checking for unwanted files...")
    
    # Files that should NOT exist (authentication/excessive features)
    unwanted_files = [
        'app/auth.py',
        'app/auth_models.py',
        'app/auth_service.py',
        'app/auth_routes.py',
        'app/security.py',
        'app/jwt_handler.py',
        '.env.auth',
        'prometheus.yml',
        'grafana/',
        'monitoring/',
    ]
    
    # Files that should exist
    required_files = [
        'app/main.py',
        'app/models.py',
        'docker-compose.yml',
        'Dockerfile',
        'requirements.txt',
    ]
    
    print("   ✅ Required files:")
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"      ✅ Found: {file_path}")
        else:
            print(f"      ❌ Missing: {file_path}")
    
    print("   🚫 Unwanted files:")
    unwanted_found = []
    for file_path in unwanted_files:
        if os.path.exists(file_path):
            unwanted_found.append(file_path)
    
    if unwanted_found:
        print(f"      ⚠️  Found unwanted files: {unwanted_found}")
        print(f"      💡 Consider removing these to match boss requirements")
    else:
        print(f"      ✅ No unwanted files found")

def check_endpoint_count():
    """Count total endpoints to ensure we don't have scope creep"""
    print("\n5. 📊 Checking endpoint count...")
    
    try:
        with open('app/main.py', 'r') as f:
            content = f.read()
        
        # Count all endpoints
        total_endpoints = len(re.findall(r'@app\.(get|post|put|delete|patch)\(', content))
        contact_endpoints = len(re.findall(r'@app\.(get|post|put|delete)\("/contacts', content))
        ml_endpoints = len(re.findall(r'@app\.(get|post|put|delete)\("/ml', content))
        other_endpoints = total_endpoints - contact_endpoints - ml_endpoints
        
        print(f"   📈 Total endpoints: {total_endpoints}")
        print(f"   👥 Contact endpoints: {contact_endpoints}")
        print(f"   🤖 ML endpoints: {ml_endpoints}")
        print(f"   🔧 Other endpoints: {other_endpoints}")
        
        # Boss requirements: contacts (5) + health (1) + root (1) + scan-image (1-3) = ~8-10 endpoints
        if total_endpoints <= 15:
            print(f"   ✅ Reasonable endpoint count for boss requirements")
        else:
            print(f"   ⚠️  High endpoint count ({total_endpoints}). Boss wanted simple API.")
            
    except Exception as e:
        print(f"   ❌ Error counting endpoints: {e}")

if __name__ == "__main__":
    # Change to project directory if script is run from elsewhere
    if os.path.basename(os.getcwd()) != 'apitest':
        if os.path.exists('apitest'):
            os.chdir('apitest')
        elif os.path.exists('/Users/beauwhitman/Projects/apitest'):
            os.chdir('/Users/beauwhitman/Projects/apitest')
    
    verify_clean_backend()
    check_endpoint_count()
    
    print("\n" + "=" * 50)
    print("🎯 BOSS REQUIREMENTS SUMMARY:")
    print("✅ Contact CRUD endpoints")
    print("✅ MongoDB integration") 
    print("✅ ML scan-image endpoint")
    print("✅ Docker compose with api + mongo")
    print("✅ Basic tests")
    print("❌ Should have NO authentication")
    print("❌ Should have minimal ML endpoints")
    print("❌ Should have minimal production monitoring")
    print("=" * 50)
