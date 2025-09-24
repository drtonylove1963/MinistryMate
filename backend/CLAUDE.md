# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Running the Application
```bash
# Install dependencies
pip install -r requirements.txt

# Run the development server
uvicorn app.main:app --reload

# Run with specific host and port
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Database Operations
```bash
# Run database migrations
alembic upgrade head

# Create new migration
alembic revision --autogenerate -m "Description of changes"

# Rollback migration
alembic downgrade -1

# Check migration status
alembic current
alembic history
```

### Testing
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

### Docker Development
```bash
# Start all services (database, redis, app)
docker-compose up --build

# Run in background
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f app
```

## Architecture Overview

### Multi-Tenant System
This is a church management SaaS application with a sophisticated multi-tenant architecture:

1. **Tenant Model**: Church serves as the primary tenant entity
2. **Tenant Isolation**: All models (User, Member, Donation, etc.) include `tenant_id` foreign keys
3. **Subdomain-based Routing**: Each church gets its own subdomain (e.g., `church-name.ministrymate.app`)
4. **Database Isolation**: PostgreSQL custom parameters (`SET app.tenant_id`) provide additional isolation
5. **Middleware**: TenantMiddleware extracts tenant context from subdomain and sets database session

### Core Components

**FastAPI Application** (`app/main.py`):
- Main FastAPI application with CORS and tenant middleware
- Health check endpoints including database connectivity verification
- Automatic database migrations handled by Docker entrypoint

**Configuration** (`app/config.py`):
- Pydantic Settings for environment variables
- Database URLs, JWT settings, Redis configuration
- Development vs production environment handling

**Database Layer**:
- **Models**: SQLAlchemy models with TenantMixin for automatic tenant filtering
- **Base Classes**: ModelBase, IdMixin, TimestampMixin, TenantMixin
- **Session Management**: Custom database sessions with tenant context

**API Structure**:
- Versioned API endpoints (`/api/v1/`)
- Modular endpoint organization (auth, churches, members, donations, etc.)
- JWT-based authentication with role-based access control

### Key Models
- **Church**: Primary tenant entity
- **User**: System users with hierarchical roles (Super Admin, Church Admin, Pastor, Member)
- **Member**: Church member profiles
- **Donation**: Financial donations with tracking
- **Donor**: Donor information and relationships
- **Payment**: Payment processing with Stripe/PayPal integration
- **Financial**: Financial records and reporting

### Authentication & Authorization
- JWT-based authentication with access and refresh tokens
- Role-based access control (RBAC) with 4 hierarchical levels
- Tenant-aware user authentication
- Password hashing with bcrypt

### Database Migrations
- Alembic-powered database migrations
- Tenant isolation enforced at database level
- Automatic migration on application startup via Docker

### External Services
- **PostgreSQL**: Primary database with custom tenant parameters
- **Redis**: Caching and Celery message broker
- **Stripe**: Payment processing
- **PayPal**: Alternative payment method
- **Email**: SMTP for notifications and receipts

## Development Workflow

1. **Database Changes**: Always create Alembic migrations after model changes
2. **API Endpoints**: Follow existing patterns in `app/api/v1/endpoints/`
3. **Testing**: Write tests for all new features using pytest
4. **Tenant Isolation**: Ensure all database queries include tenant filtering
5. **Environment Variables**: Use `.env` file for local development

## Environment Configuration

### Required Environment Variables
```bash
DATABASE_URL=postgresql://ministrymate:ministrymate123@localhost:5432/ministrymate
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-secret-key-here
ENVIRONMENT=development
DEBUG=true
```

### Optional Variables
```bash
# JWT Configuration
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,http://localhost:8080

# Email Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Payment Processing
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
PAYPAL_CLIENT_ID=your-paypal-client-id
PAYPAL_CLIENT_SECRET=your-paypal-client-secret
```

## Docker Development

### Services
- **postgres**: PostgreSQL 15 database
- **redis**: Redis 7 for caching
- **app**: FastAPI application
- **db-migrate**: Database migration service

### Development Setup
1. Copy `.env.example` to `.env`
2. Update database credentials if needed
3. Run `docker-compose up --build`
4. Application available at `http://localhost:8000`

### Production Deployment
Use `docker-compose --profile production up -d` for production deployment with SSL/HTTPS support.

## Testing Strategy

### Test Types
- **Unit Tests**: Individual component testing
- **Integration Tests**: API endpoint testing with database
- **Authentication Tests**: JWT token validation and permissions
- **Tenant Isolation Tests**: Verify data separation between tenants

### Test Database
- Uses separate `ministrymate_test` database
- Automatic database setup and teardown
- Test fixtures for common data scenarios

## Common Issues and Solutions

### Database Connection Issues
- Ensure PostgreSQL is running on port 5432
- Check `DATABASE_URL` in `.env` file
- Verify database user has proper permissions

### Migration Failures
- Run `alembic current` to check migration status
- Use `alembic upgrade head` to apply pending migrations
- Check database schema consistency

### Tenant Isolation Problems
- Verify TenantMiddleware is properly configured
- Check that all models inherit from TenantMixin
- Ensure database sessions include tenant context

### JWT Authentication Issues
- Verify `SECRET_KEY` is properly set
- Check token expiration settings
- Validate user roles and permissions