# Docker Deployment Guide

## Overview

This project includes a complete Docker setup with FastAPI, MongoDB, and Mongo Express for database administration. The setup supports both development and production environments with authentication enabled.

## Services

### 🚀 **API Service** (`api`)
- **FastAPI application** with authentication system
- **Port**: 8000
- **Features**: Contact management, ML/CV endpoints, JWT authentication
- **Health check**: Available at `http://localhost:8000/health`

### 🗄️ **MongoDB Service** (`mongo`)
- **MongoDB 7.0** with authentication enabled
- **Port**: 27017 (exposed in development)
- **Credentials**: admin/password
- **Database**: contactdb
- **Features**: Data persistence, health checks, auto-initialization

### 🌐 **Mongo Express** (`mongo-express`)
- **Web-based MongoDB admin interface**
- **Port**: 8081
- **URL**: http://localhost:8081
- **Credentials**: admin/admin123

## Quick Start

### 1. Development Environment
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

### 2. Development with Live Reload
```bash
# Use development override (enables debug mode, live reload)
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d
```

### 3. Production Environment
```bash
# Use production override (optimized for production)
docker-compose -f docker-compose.yml -f docker-compose.production.yml up -d
```

## Service URLs

| Service | URL | Credentials |
|---------|-----|-------------|
| FastAPI API | http://localhost:8000 | JWT tokens |
| API Documentation | http://localhost:8000/docs | - |
| MongoDB | mongodb://localhost:27017 | admin/password |
| Mongo Express | http://localhost:8081 | admin/admin123 |

## Database Initialization

The MongoDB service automatically initializes with:

### 📁 **Collections**
- `contacts` - Contact information storage
- `users` - User accounts for authentication
- `api_keys` - API key management

### 🔍 **Indexes**
- Optimized indexes for performance
- Unique constraints on emails and usernames

### 👤 **Default Admin User**
- **Username**: `admin`
- **Password**: `AdminPass123!`
- **Email**: `admin@example.com`
- **Role**: `admin`

### 📞 **Sample Data**
- 3 sample contacts for testing

## Environment Variables

### API Service Variables
```bash
MONGODB_URL=mongodb://admin:password@mongo:27017/contactdb?authSource=admin
SECRET_KEY=your-super-secret-jwt-key-change-this-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
ENVIRONMENT=production
LOG_LEVEL=INFO
DEBUG=false
```

### MongoDB Variables
```bash
MONGO_INITDB_ROOT_USERNAME=admin
MONGO_INITDB_ROOT_PASSWORD=password
MONGO_INITDB_DATABASE=contactdb
```

## Testing the Setup

### 1. Health Check
```bash
curl http://localhost:8000/health
```

### 2. API Documentation
Visit: http://localhost:8000/docs

### 3. Authentication Test
```bash
# Login with default admin user
curl -X POST "http://localhost:8000/auth/login-json" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "AdminPass123!"
  }'

# Use the returned token for authenticated requests
curl -H "Authorization: Bearer <token>" \
  "http://localhost:8000/contacts"
```

### 4. Database Access
- **Mongo Express**: http://localhost:8081 (admin/admin123)
- **Direct MongoDB**: `mongodb://admin:password@localhost:27017/contactdb?authSource=admin`

## Volume Mounts

### 📁 **Persistent Data**
- `mongo_data` - MongoDB data persistence
- `mongo_config` - MongoDB configuration
- `./logs` - Application logs

### 🔄 **Development**
- `./app` - Live code reload in development

## Docker Commands

### 🏗️ **Build & Deploy**
```bash
# Build the API image
docker-compose build api

# Start services in background
docker-compose up -d

# Scale API service
docker-compose up -d --scale api=3
```

### 📊 **Monitoring**
```bash
# View service status
docker-compose ps

# View logs
docker-compose logs -f api
docker-compose logs -f mongo

# Monitor resource usage
docker stats
```

### 🧹 **Cleanup**
```bash
# Stop and remove containers
docker-compose down

# Remove containers and networks
docker-compose down --remove-orphans

# Remove everything including volumes (⚠️ DATA LOSS)
docker-compose down -v --remove-orphans
```

## Production Deployment

### 🔒 **Security Considerations**
1. **Change default passwords**:
   ```bash
   # MongoDB admin password
   MONGO_INITDB_ROOT_PASSWORD=secure-password
   
   # JWT secret key
   SECRET_KEY=very-long-random-secret-key
   
   # Mongo Express credentials
   ME_CONFIG_BASICAUTH_PASSWORD=secure-admin-password
   ```

2. **Environment Variables**:
   - Use `.env` file or external secret management
   - Never commit secrets to version control

3. **Network Security**:
   - Don't expose MongoDB port in production
   - Use HTTPS/TLS for API endpoints
   - Consider removing Mongo Express in production

### 🚀 **Production Deployment Steps**
```bash
# 1. Set environment variables
export SECRET_KEY="your-production-secret"
export MONGO_PASSWORD="secure-mongo-password"

# 2. Deploy with production config
docker-compose -f docker-compose.yml -f docker-compose.production.yml up -d

# 3. Verify deployment
curl https://your-domain.com/health
```

## Troubleshooting

### 🔧 **Common Issues**

1. **Port conflicts**:
   ```bash
   # Check what's using port 8000
   lsof -i :8000
   
   # Change ports in docker-compose.yml if needed
   ```

2. **Database connection issues**:
   ```bash
   # Check MongoDB logs
   docker-compose logs mongo
   
   # Test connection
   docker-compose exec mongo mongosh -u admin -p password
   ```

3. **Permission issues**:
   ```bash
   # Fix log directory permissions
   sudo chown -R $USER:$USER ./logs
   
   # Fix MongoDB data permissions
   sudo chown -R 999:999 ./mongo-data
   ```

### 📋 **Health Checks**
- **API**: `GET /health` - Returns service status
- **MongoDB**: Built-in health check with mongosh ping
- **Dependencies**: API waits for MongoDB to be healthy

## Development Workflow

### 1. **Local Development**
```bash
# Start with development config
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d

# View API logs with auto-reload
docker-compose logs -f api
```

### 2. **Testing**
```bash
# Run tests in container
docker-compose exec api python -m pytest

# Run authentication tests
docker-compose exec api python test_auth.py
```

### 3. **Database Management**
- **Mongo Express**: http://localhost:8081
- **Direct access**: `docker-compose exec mongo mongosh -u admin -p password contactdb`

## Next Steps

1. **SSL/HTTPS**: Add reverse proxy (Nginx) for HTTPS
2. **Monitoring**: Add Prometheus/Grafana for metrics
3. **Backup**: Implement MongoDB backup strategy
4. **CI/CD**: Add automated deployment pipeline
5. **Scaling**: Use Docker Swarm or Kubernetes for multi-node deployment
