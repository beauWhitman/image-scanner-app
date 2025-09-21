# Authentication System Documentation

## Overview

The API now includes a comprehensive JWT-based authentication system with user management, role-based access control, and secure endpoints.

## Features

### 🔐 Authentication
- JWT (JSON Web Tokens) for stateless authentication
- Secure password hashing using bcrypt
- Access token expiration (configurable, default 30 minutes)
- Role-based access control (Admin, User, Read-only)

### 👥 User Management
- User registration with validation
- User login (form data and JSON)
- User profile management
- Password change functionality
- Admin user management

### 🛡️ Security Features
- Strong password requirements (uppercase, lowercase, digits, special characters)
- Protection against duplicate usernames/emails
- Rate limiting on authentication endpoints
- Secure password storage (never stored in plain text)
- API key management for service-to-service authentication

### 🔑 User Roles
- **Admin**: Full access to all endpoints including user management
- **User**: Access to personal data and standard API functionality
- **Read-only**: Limited access to read operations

## API Endpoints

### Authentication Endpoints

#### Register User
```http
POST /auth/register
Content-Type: application/json

{
  "username": "johndoe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "password": "SecurePass123!",
  "role": "user"
}
```

#### Login (Form Data)
```http
POST /auth/login
Content-Type: application/x-www-form-urlencoded

username=johndoe&password=SecurePass123!
```

#### Login (JSON)
```http
POST /auth/login-json
Content-Type: application/json

{
  "username": "johndoe",
  "password": "SecurePass123!"
}
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### Get Current User Profile
```http
GET /auth/me
Authorization: Bearer <access_token>
```

#### Update User Profile
```http
PUT /auth/me
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "email": "newemail@example.com",
  "full_name": "John Smith"
}
```

#### Change Password
```http
POST /auth/change-password
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "current_password": "SecurePass123!",
  "new_password": "NewSecurePass123!"
}
```

### Admin-Only Endpoints

#### List All Users
```http
GET /auth/users?skip=0&limit=100
Authorization: Bearer <admin_access_token>
```

#### Get User by ID
```http
GET /auth/users/{user_id}
Authorization: Bearer <admin_access_token>
```

#### Update User
```http
PUT /auth/users/{user_id}
Authorization: Bearer <admin_access_token>
Content-Type: application/json

{
  "email": "updated@example.com",
  "role": "admin",
  "is_active": false
}
```

#### Delete User
```http
DELETE /auth/users/{user_id}
Authorization: Bearer <admin_access_token>
```

### API Key Management

#### Create API Key
```http
POST /auth/api-keys
Authorization: Bearer <access_token>
Content-Type: application/x-www-form-urlencoded

name=MyService&permissions=read,write
```

#### List API Keys
```http
GET /auth/api-keys
Authorization: Bearer <access_token>
```

#### Delete API Key
```http
DELETE /auth/api-keys/{key_id}
Authorization: Bearer <access_token>
```

## Protected Endpoints

All contact and ML endpoints now require authentication:

### Contact Endpoints (All require authentication)
- `GET /contacts` - List contacts
- `GET /contacts/{id}` - Get specific contact
- `POST /contacts` - Create contact
- `PUT /contacts/{id}` - Update contact
- `DELETE /contacts/{id}` - Delete contact

### ML Endpoints (All require authentication)
- `POST /ml/image/info` - Get image information
- `POST /ml/image/resize` - Resize image
- `POST /ml/image/edges` - Edge detection
- `POST /ml/image/blur` - Blur image
- `POST /ml/image/classify` - Classify image

## Usage Examples

### 1. Register and Login
```bash
# Register a new user
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "full_name": "Test User",
    "password": "TestPass123!",
    "role": "user"
  }'

# Login to get access token
curl -X POST "http://localhost:8000/auth/login-json" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "TestPass123!"
  }'
```

### 2. Access Protected Endpoints
```bash
# Use the token from login response
TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

# Get user profile
curl -X GET "http://localhost:8000/auth/me" \
  -H "Authorization: Bearer $TOKEN"

# Access contacts
curl -X GET "http://localhost:8000/contacts" \
  -H "Authorization: Bearer $TOKEN"

# Create a contact
curl -X POST "http://localhost:8000/contacts" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "123-456-7890"
  }'
```

### 3. Admin Operations
```bash
# Register admin user
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "email": "admin@example.com",
    "full_name": "Admin User",
    "password": "AdminPass123!",
    "role": "admin"
  }'

# Login as admin
ADMIN_TOKEN=$(curl -X POST "http://localhost:8000/auth/login-json" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "AdminPass123!"
  }' | jq -r '.access_token')

# List all users
curl -X GET "http://localhost:8000/auth/users" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

## Password Requirements

Passwords must meet the following criteria:
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one digit
- At least one special character (`!@#$%^&*()_+-=[]{}|;:,.<>?`)

## Configuration

### Environment Variables

```bash
# Authentication
SECRET_KEY=your-super-secret-jwt-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Password Requirements
PASSWORD_MIN_LENGTH=8
PASSWORD_REQUIRE_UPPERCASE=true
PASSWORD_REQUIRE_LOWERCASE=true
PASSWORD_REQUIRE_DIGITS=true
PASSWORD_REQUIRE_SPECIAL=true

# Security
MAX_LOGIN_ATTEMPTS=5
LOCKOUT_DURATION_MINUTES=15
```

## Testing the Authentication System

### Automated Testing
Run the authentication test script:
```bash
python test_auth.py
```

### Manual Testing
1. Start the API server
2. Visit `http://localhost:8000/docs` for interactive API documentation
3. Use the authentication endpoints to register and login
4. Copy the access token from login response
5. Use "Authorize" button in Swagger UI to set the bearer token
6. Test protected endpoints

## Security Best Practices

1. **Change the SECRET_KEY**: Use a long, random, secure key in production
2. **Use HTTPS**: Always use HTTPS in production to protect tokens in transit
3. **Token Expiration**: Keep access token expiration short (30 minutes recommended)
4. **Implement Refresh Tokens**: For production, implement refresh token mechanism
5. **Rate Limiting**: Configure appropriate rate limits for authentication endpoints
6. **Password Policies**: Enforce strong password requirements
7. **Account Lockout**: Implement account lockout after failed login attempts
8. **Audit Logging**: Log authentication events for security monitoring

## Database Schema

### Users Collection
```json
{
  "_id": "ObjectId",
  "username": "string (unique)",
  "email": "string (unique)",
  "full_name": "string",
  "hashed_password": "string",
  "role": "admin|user|readonly",
  "is_active": "boolean",
  "is_verified": "boolean",
  "created_at": "datetime",
  "last_login": "datetime",
  "login_count": "integer"
}
```

### API Keys Collection
```json
{
  "_id": "ObjectId",
  "name": "string",
  "key_hash": "string",
  "user_id": "string",
  "permissions": ["array of strings"],
  "is_active": "boolean",
  "created_at": "datetime",
  "last_used": "datetime",
  "expires_at": "datetime"
}
```

## Error Codes

- `400` - Bad Request (validation errors, invalid data)
- `401` - Unauthorized (invalid credentials, invalid token)
- `403` - Forbidden (insufficient permissions, no token)
- `404` - Not Found (user not found)
- `422` - Unprocessable Entity (validation errors)
- `500` - Internal Server Error (server errors)

## Next Steps

1. **Implement Refresh Tokens**: Add refresh token mechanism for better security
2. **Email Verification**: Add email verification for new user accounts
3. **Password Reset**: Implement password reset functionality via email
4. **Two-Factor Authentication**: Add 2FA support for enhanced security
5. **OAuth Integration**: Add support for OAuth providers (Google, GitHub, etc.)
6. **Audit Logging**: Implement comprehensive audit logging
7. **Session Management**: Add session management and concurrent login controls
