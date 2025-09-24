# MinistryMate Backend API

A comprehensive FastAPI backend for church management with multi-tenant architecture, built with PostgreSQL, SQLAlchemy, and JWT authentication.

## Features

- **Multi-tenant Architecture**: Subdomain-based tenant isolation
- **Authentication & Authorization**: JWT-based auth with role-based access control (RBAC)
- **Church Management**: Complete church registration and management
- **Member Management**: Full member directory with profiles and statistics
- **User Management**: User accounts with hierarchical roles
- **RESTful API**: Well-structured REST endpoints with OpenAPI documentation
- **Database Migrations**: Alembic-powered database migrations
- **Comprehensive Testing**: Unit and integration tests with pytest
- **Docker Support**: Containerized deployment with Docker Compose

## Technology Stack

- **Backend**: FastAPI, Python 3.11
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy 2.0
- **Authentication**: JWT tokens with bcrypt password hashing
- **Migrations**: Alembic
- **Testing**: pytest, httpx
- **Containerization**: Docker, Docker Compose
- **Caching**: Redis (optional)

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis (optional, for caching)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd backend
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials and other settings
   ```

4. **Set up the database**
   ```bash
   # Create database
   createdb ministrymate

   # Run migrations
   alembic upgrade head
   ```

5. **Run the application**
   ```bash
   uvicorn app.main:app --reload
   ```

The API will be available at `http://localhost:8000`

### API Documentation

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI Schema**: `http://localhost:8000/openapi.json`

## Docker Setup

### Using Docker Compose

1. **Build and run all services**
   ```bash
   docker-compose up --build
   ```

2. **Run in background**
   ```bash
   docker-compose up -d
   ```

3. **Stop services**
   ```bash
   docker-compose down
   ```

### Production Deployment

For production deployment, use the production profile:

```bash
docker-compose --profile production up -d
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/register-church` - Church registration
- `POST /api/v1/auth/refresh` - Refresh access token
- `POST /api/v1/auth/logout` - User logout
- `GET /api/v1/auth/me` - Get current user info

### Churches
- `GET /api/v1/churches` - List churches
- `POST /api/v1/churches` - Create church
- `GET /api/v1/churches/{id}` - Get church details
- `PUT /api/v1/churches/{id}` - Update church
- `DELETE /api/v1/churches/{id}` - Delete church
- `GET /api/v1/churches/{id}/stats` - Get church statistics

### Users
- `GET /api/v1/users` - List users
- `POST /api/v1/users` - Create user
- `GET /api/v1/users/{id}` - Get user details
- `PUT /api/v1/users/{id}` - Update user
- `DELETE /api/v1/users/{id}` - Delete user

### Members
- `GET /api/v1/members` - List members
- `POST /api/v1/members` - Create member
- `GET /api/v1/members/{id}` - Get member details
- `PUT /api/v1/members/{id}` - Update member
- `DELETE /api/v1/members/{id}` - Delete member
- `GET /api/v1/members/stats/summary` - Get member statistics

## User Roles

1. **Super Admin** - Full system access
2. **Church Admin** - Church management access
3. **Pastor** - Limited management access
4. **Member** - Basic access

## Testing

### Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_auth.py

# Run tests with verbose output
pytest -v
```

### Test Coverage

The test suite includes:
- Authentication endpoints
- Church management
- User management
- Member management
- Role-based permissions
- Database operations
- API validation

## Database Migrations

### Create Migration

```bash
# Generate migration file
alembic revision --autogenerate -m "Description of changes"

# Apply migration
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### Migration Commands

```bash
# Show current revision
alembic current

# Show history
alembic history

# Upgrade to specific revision
alembic upgrade <revision_id>
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | - |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379` |
| `SECRET_KEY` | JWT secret key | - |
| `ALGORITHM` | JWT algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token expiration | `30` |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token expiration | `7` |
| `DEBUG` | Debug mode | `true` |
| `ENVIRONMENT` | Environment | `development` |

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry
│   ├── config.py               # Configuration management
│   ├── api/
│   │   ├── v1/
│   │   │   ├── router.py       # Main API router
│   │   │   └── endpoints/     # API endpoints
│   ├── core/                  # Core utilities
│   │   ├── security.py        # Authentication & JWT
│   │   └── permissions.py     # RBAC system
│   ├── crud/                  # Database operations
│   ├── database/              # Database configuration
│   ├── middleware/            # Custom middleware
│   ├── models/                # SQLAlchemy models
│   └── schemas/               # Pydantic schemas
├── alembic/                   # Database migrations
├── tests/                     # Test suite
├── docker-compose.yml         # Docker Compose configuration
├── Dockerfile                # Docker configuration
└── requirements.txt          # Python dependencies
```

## Multi-Tenant Architecture

The system implements subdomain-based tenant isolation:

1. **Tenant Resolution**: Middleware extracts subdomain from request
2. **Database Isolation**: All queries are filtered by tenant_id
3. **Authentication**: JWT tokens include tenant context
4. **Authorization**: Role-based access control per tenant

## Security Features

- **Password Hashing**: bcrypt with salt rounds
- **JWT Tokens**: Secure token-based authentication
- **Role-Based Access**: Granular permission system
- **Input Validation**: Pydantic schema validation
- **SQL Injection Protection**: SQLAlchemy ORM
- **CORS**: Configurable CORS middleware
- **Rate Limiting**: Optional rate limiting middleware

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions:
- Create an issue in the repository
- Check the API documentation at `/docs`
- Review the test files for usage examples