# MinistryMate Database Setup Guide

This guide provides comprehensive instructions for setting up and configuring the MinistryMate database with tenant isolation system using PostgreSQL.

## 📋 Overview

MinistryMate uses a sophisticated tenant isolation system where:
- **Church** serves as the primary tenant entity
- All other models (User, Member, etc.) have `tenant_id` foreign keys referencing Church.id
- PostgreSQL custom parameters (`SET app.tenant_id`) provide additional isolation
- Alembic manages database migrations
- Each tenant's data is properly separated and isolated

## 🚀 Quick Start

### Prerequisites

- PostgreSQL 12+ installed and running
- Python 3.8+ with required packages
- PostgreSQL superuser access (default: postgres/postgres) for database creation

### Database Configuration Requirements

The application requires a properly configured PostgreSQL database. You have two options:

#### Option 1: Use Development Defaults (Recommended for getting started)
The setup scripts and configuration are pre-configured to work with:
- **Application User**: `ministrymate` with password `ministrymate123`
- **Database**: `ministrymate` and `ministrymate_test`
- **Superuser**: `postgres` with password `postgres` (for database creation)

#### Option 2: Custom Configuration
If your PostgreSQL setup uses different credentials:
1. Copy `.env.example` to `.env` and update the `DATABASE_URL` and `DATABASE_TEST_URL`
2. Set environment variables for superuser access when running setup:
   ```bash
   export PGHOST=your_postgres_host
   export PGPORT=your_postgres_port
   export PGSUPERUSER=your_superuser_name
   export PGSUPERPASS=your_superuser_password
   ```

#### Environment Variables
The setup scripts use these environment variables (with defaults):
- `PGHOST=localhost` - PostgreSQL host
- `PGPORT=5432` - PostgreSQL port
- `PGSUPERUSER=postgres` - PostgreSQL superuser name
- `PGSUPERPASS=postgres` - PostgreSQL superuser password

### 1-Step Setup

```bash
cd backend
python setup_database.py
```

This script will:
- Create the `ministrymate` database and user
- Run all Alembic migrations
- Set up PostgreSQL custom parameters
- Create sample tenant data
- Verify the setup

### Manual Setup

If you prefer manual setup or need to troubleshoot:

## 🔧 Manual Database Setup

### 1. PostgreSQL Configuration

#### Install PostgreSQL
```bash
# Ubuntu/Debian
sudo apt-get install postgresql postgresql-contrib

# macOS
brew install postgresql

# Windows
# Download from https://www.postgresql.org/download/windows/
```

#### Set Default User Password
```bash
sudo -u postgres psql
ALTER USER postgres PASSWORD 'postgres';
\q
```

### 2. Create Database and User

```bash
sudo -u postgres psql
CREATE USER ministrymate WITH PASSWORD 'ministrymate123';
CREATE DATABASE ministrymate WITH OWNER ministrymate;
CREATE DATABASE ministrymate_test WITH OWNER ministrymate;
GRANT ALL PRIVILEGES ON DATABASE ministrymate TO ministrymate;
GRANT ALL PRIVILEGES ON DATABASE ministrymate_test TO ministrymate;
\q
```

### 3. Environment Configuration

Copy and configure the environment file:

```bash
cp .env.example .env
```

Edit `.env` with your database credentials:
```env
DATABASE_URL=postgresql://ministrymate:ministrymate123@localhost:5432/ministrymate
DATABASE_TEST_URL=postgresql://ministrymate:ministrymate123@localhost:5432/ministrymate_test
```

### 4. Run Migrations

```bash
# Install dependencies
pip install alembic psycopg2-binary

# Run migrations
alembic upgrade head
```

### 5. Verify Setup

```bash
# Test database connection
python test_db_connection.py

# Verify tenant isolation
python verify_tenant_isolation.py
```

## 🏗️ Database Architecture

### Tenant Isolation System

The application uses a **multi-tenant architecture** with the following components:

#### 1. Church Model (Tenant Entity)
```python
class Church(BaseModel):
    """Church model representing a tenant."""
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    subdomain = Column(String(100), nullable=False, unique=True)
    # ... other church fields
```

#### 2. Tenant-Aware Models
All tenant-specific models inherit from `TenantModel`:

```python
class TenantModel(Base, IdMixin, TimestampMixin, TenantMixin):
    """Base model for tenant-aware entities."""
    __abstract__ = True

class User(TenantModel):
    """User model for authentication and authorization."""
    church_id = Column(Integer, ForeignKey('church.id'), nullable=False)
    # ... user fields
```

#### 3. Tenant Context System
```python
# Set tenant context
set_tenant_context(church_id)

# Get current tenant
current_tenant = get_current_tenant_id()

# Tenant-aware queries
church_users = User.get_tenant_filtered_query(session, church_id)
```

### Database Schema

```
church (Tenant Entity)
├── id (Primary Key)
├── name
├── subdomain
├── description
└── ... church-specific fields

user (Tenant-Aware)
├── id (Primary Key)
├── church_id (Foreign Key → church.id)
├── email
├── hashed_password
└── ... user-specific fields

member (Tenant-Aware)
├── id (Primary Key)
├── church_id (Foreign Key → church.id)
├── user_id (Foreign Key → user.id)
└── ... member-specific fields
```

## 🔒 Tenant Isolation Features

### 1. Foreign Key Constraints
All tenant-aware models have `church_id` foreign keys ensuring data integrity.

### 2. PostgreSQL Custom Parameters
```sql
-- Set tenant context in PostgreSQL (if supported)
SET app.tenant_id = 1;

-- Show current tenant (if supported)
SHOW app.tenant_id;
```

**Note:** PostgreSQL custom parameters like `app.tenant_id` are not available on stock PostgreSQL installations. This feature requires:
- Custom PostgreSQL extensions
- Or Row Level Security (RLS) implementation
- Or application-level tenant isolation (currently implemented)

The application uses `church_id` foreign keys for tenant isolation by default, which works on all PostgreSQL installations.

### 3. Tenant-Aware Query Methods
```python
# Get tenant-filtered query
tenant_users = User.get_tenant_filtered_query(session, church_id)

# Create tenant-aware instance
new_user = User.create_tenant_filtered(session, church_id, **user_data)
```

### 4. Session-level Isolation
```python
# Database session with tenant context
with get_db_session() as session:
    set_tenant_context(church_id)
    # All queries in this session will be tenant-aware
```

## 🧪 Testing and Verification

### 1. Database Connectivity Test
```bash
python test_db_connection.py
```

This script tests:
- PostgreSQL connection
- Database accessibility
- PostgreSQL custom parameter support
- Tenant context system
- Model schema compatibility
- Alembic migration status

### 2. Tenant Isolation Verification
```bash
python verify_tenant_isolation.py
```

This script verifies:
- Tenant context functionality
- Cross-tenant data isolation
- Tenant entity relationships
- Foreign key constraints
- PostgreSQL custom parameters

### 3. Sample Data Creation
The setup script creates test data:
- 2 churches (tenants)
- 8 users (4 per church)
- 8 member profiles (4 per church)
- Admin, pastor, and member roles

## 🔍 Troubleshooting

### Common Issues

#### 1. PostgreSQL Connection Failed
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Restart PostgreSQL
sudo systemctl restart postgresql

# Check connection
psql -h localhost -U postgres -d postgres
```

#### 2. Permission Denied
```bash
# Grant proper permissions
sudo -u postgres psql
GRANT ALL PRIVILEGES ON DATABASE ministrymate TO ministrymate;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO ministrymate;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO ministrymate;
```

#### 3. Migration Failures
```bash
# Check migration status
alembic current
alembic history

# Rollback and retry
alembic downgrade base
alembic upgrade head
```

#### 4. PostgreSQL Custom Parameter Issues
```bash
# Check if custom parameters are supported
sudo -u postgres psql -d ministrymate
SHOW app.tenant_id;
```

### Error Messages and Solutions

| Error | Solution |
|-------|----------|
| `FATAL: database "ministrymate" does not exist` | Run setup script or create database manually |
| `FATAL: password authentication failed` | Check `.env` file credentials |
| `Alembic command failed` | Install alembic: `pip install alembic` |
| `ImportError: No module named 'psycopg2'` | Install PostgreSQL adapter: `pip install psycopg2-binary` |
| `Relation "church" does not exist` | Run migrations: `alembic upgrade head` |

## 🛠️ Development Workflow

### 1. Making Schema Changes
```bash
# Generate migration
alembic revision --autogenerate -m "Description of changes"

# Apply migration
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### 2. Adding New Tenant-Aware Models
```python
from app.models.base import TenantModel

class NewModel(TenantModel):
    """New tenant-aware model."""
    __tablename__ = "new_model"

    # Additional fields
    field_name = Column(String(255), nullable=False)

    # Relationships
    church = relationship("Church", back_populates="new_models")
```

### 3. Testing Changes
```bash
# Run connectivity test
python test_db_connection.py

# Run isolation verification
python verify_tenant_isolation.py

# Run existing tests
python -m pytest tests/
```

## 📊 Production Considerations

### 1. Security
- Change default passwords in production
- Use SSL/TLS for database connections
- Implement proper user authentication
- Use environment variables for sensitive data

### 2. Performance
- Configure proper connection pooling
- Use database indexing for tenant_id columns
- Implement query caching
- Monitor database performance

### 3. Backup Strategy
- Regular database backups
- Tenant-specific backup options
- Point-in-time recovery
- Backup verification procedures

### 4. Scaling
- Database sharding strategies
- Read replicas for scaling
- Connection pooling optimization
- Query performance monitoring

## 📚 API Integration

### 1. FastAPI Integration
The database system integrates with FastAPI through:
- Dependency injection for database sessions
- Tenant context middleware
- Automatic tenant isolation in endpoints

### 2. Common Operations
```python
# Get tenant-specific users
@router.get("/users/")
async def get_tenant_users(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    set_tenant_context(current_user.church_id)
    users = User.get_tenant_filtered_query(db, current_user.church_id)
    return users
```

## 🔄 Maintenance

### 1. Regular Tasks
- Monitor database performance
- Update PostgreSQL extensions
- Clean up orphaned data
- Optimize database queries

### 2. Migration Management
- Test migrations in staging environment
- Backup before major migrations
- Document schema changes
- Rollback procedures

## 🤝 Contributing

When contributing to the database schema:
1. Always create migrations for schema changes
2. Test tenant isolation after changes
3. Update documentation
4. Run all verification scripts

## 📞 Support

For database-related issues:
1. Check this documentation
2. Run verification scripts
3. Review error messages
4. Check PostgreSQL logs
5. Contact development team

---

**Note**: This setup guide assumes you have PostgreSQL installed and running with default configurations. Adjust settings according to your specific deployment environment.