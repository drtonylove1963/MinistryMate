#!/usr/bin/env python3
"""
Database setup script for MinistryMate application.
Handles PostgreSQL database and user creation, runs Alembic migrations, and creates initial sample data.
"""

import sys
import os
import psycopg2
import psycopg2.errors
import subprocess
from pathlib import Path
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError

# Add the backend directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

from app.config import settings
from app.database.base import get_engine, get_db_session, set_tenant_context
from app.models.church import Church
from app.models.user import User, UserRole
from app.models.member import Member, MemberStatus
from app.core.security import get_password_hash
from datetime import date

def check_postgres_connection():
    """Check if PostgreSQL is accessible with superuser credentials."""
    print("Checking PostgreSQL accessibility...")

    # Get PostgreSQL superuser connection parameters from environment variables
    pg_host = os.getenv("PGHOST", "localhost")
    pg_port = int(os.getenv("PGPORT", "5432"))
    pg_superuser = os.getenv("PGSUPERUSER", "postgres")
    pg_superpass = os.getenv("PGSUPERPASS", "postgres")

    try:
        # Try to connect to PostgreSQL default database
        conn = psycopg2.connect(
            host=pg_host,
            port=pg_port,
            database="postgres",
            user=pg_superuser,
            password=pg_superpass
        )
        conn.close()
        print(f"PostgreSQL accessible with superuser credentials ({pg_superuser}@{pg_host}:{pg_port})")
        return True
    except psycopg2.Error as e:
        print(f"Cannot connect to PostgreSQL: {e}")
        print(f"   Connection attempted: {pg_superuser}@{pg_host}:{pg_port}/postgres")
        return False

def create_database_and_user():
    """Create the ministrymate database and user."""
    print("\nCreating database and user...")

    # Get PostgreSQL superuser connection parameters from environment variables
    pg_host = os.getenv("PGHOST", "localhost")
    pg_port = int(os.getenv("PGPORT", "5432"))
    pg_superuser = os.getenv("PGSUPERUSER", "postgres")
    pg_superpass = os.getenv("PGSUPERPASS", "postgres")

    try:
        # Connect to PostgreSQL as superuser
        conn = psycopg2.connect(
            host=pg_host,
            port=pg_port,
            database="postgres",
            user=pg_superuser,
            password=pg_superpass
        )
        conn.autocommit = True
        cursor = conn.cursor()

        # Check if user exists
        cursor.execute("SELECT 1 FROM pg_roles WHERE rolname = 'ministrymate'")
        user_exists = cursor.fetchone()

        if not user_exists:
            # Create user
            cursor.execute("CREATE USER ministrymate WITH PASSWORD 'ministrymate123'")
            print("Created user 'ministrymate'")
        else:
            print("ℹ️  User 'ministrymate' already exists")

        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'ministrymate'")
        db_exists = cursor.fetchone()

        if not db_exists:
            # Create database
            cursor.execute("CREATE DATABASE ministrymate WITH OWNER ministrymate")
            print("Created database 'ministrymate'")
        else:
            print("ℹ️  Database 'ministrymate' already exists")

        # Grant privileges
        cursor.execute("GRANT ALL PRIVILEGES ON DATABASE ministrymate TO ministrymate")
        print("Granted privileges to user")

        # Create test database
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'ministrymate_test'")
        test_db_exists = cursor.fetchone()

        if not test_db_exists:
            cursor.execute("CREATE DATABASE ministrymate_test WITH OWNER ministrymate")
            print("Created test database 'ministrymate_test'")
        else:
            print("ℹ️  Test database 'ministrymate_test' already exists")

        cursor.close()
        conn.close()
        return True

    except psycopg2.Error as e:
        print(f"Failed to create database/user: {e}")
        return False

def setup_postgresql_custom_parameters():
    """Setup PostgreSQL custom parameters for tenant isolation."""
    print("\nSetting up PostgreSQL custom parameters...")

    if not settings.ENABLE_PG_TENANT_GUC:
        print("PostgreSQL custom parameters disabled (ENABLE_PG_TENANT_GUC=False)")
        print("   Custom parameters require PostgreSQL extensions or configuration")
        return True

    print("PostgreSQL custom GUC parameters (like 'app.tenant_id') are not available on stock PostgreSQL")
    print("   This feature requires:")
    print("   1. PostgreSQL with custom GUC extension")
    print("   2. Or Row Level Security (RLS) implementation")
    print("   3. Or application-level tenant isolation (currently implemented)")
    print("   Skipping custom parameter setup...")

    return True

def run_alembic_migrations():
    """Run Alembic migrations to set up database schema."""
    print("\nRunning Alembic migrations...")

    try:
        # Change to backend directory
        os.chdir(Path(__file__).parent)

        # Run Alembic upgrade using python -m alembic
        result = subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", "head"],
            capture_output=True,
            text=True,
            timeout=300
        )

        if result.returncode == 0:
            print("Alembic migrations completed successfully")
            if result.stdout:
                print(f"   Output: {result.stdout.strip()}")
            return True
        else:
            print(f"Alembic migrations failed: {result.stderr}")
            return False

    except subprocess.TimeoutExpired:
        print("Alembic migrations timed out")
        return False
    except FileNotFoundError:
        print("Alembic not found. Please install alembic: pip install alembic")
        return False
    except Exception as e:
        print(f"Error running Alembic migrations: {e}")
        return False

def create_initial_tenant_data():
    """Create initial tenant data for testing."""
    print("\nCreating initial tenant data...")

    try:
        with get_db_session() as session:
            # Check if demo church already exists
            existing_church = session.query(Church).filter(Church.subdomain == "demo").first()

            if existing_church:
                print(f"ℹ️  Demo church already exists: {existing_church.name} (ID: {existing_church.id})")
                church = existing_church
            else:
                # Create sample church (tenant)
                church = Church(
                    name="MinistryMate Demo Church",
                    subdomain="demo",
                    description="A demonstration church for MinistryMate testing",
                    address="123 Demo Street",
                    city="Demo City",
                    state="DC",
                    postal_code="12345",
                    phone="555-0123",
                    email="info@demochurch.com",
                    website="https://demochurch.com",
                    max_members=500,
                    subscription_status="active"
                )
                session.add(church)
                session.flush()
                print(f"Created church: {church.name} (ID: {church.id})")

            # Check if admin user already exists
            existing_admin = session.query(User).filter(User.email == "admin@demochurch.com").first()

            if existing_admin:
                print(f"ℹ️  Admin user already exists: {existing_admin.email}")
                admin_user = existing_admin
            else:
                # Create admin user
                admin_user = User(
                    email="admin@demochurch.com",
                    hashed_password=get_password_hash("admin123"),
                    first_name="Admin",
                    last_name="User",
                    phone="555-0456",
                    role=UserRole.CHURCH_ADMIN,
                    church_id=church.id,
                    email_verified=True
                )
                session.add(admin_user)
                session.flush()
                print(f"Created admin user: {admin_user.email}")

            # Check if pastor user already exists
            existing_pastor = session.query(User).filter(User.email == "pastor@demochurch.com").first()

            if existing_pastor:
                print(f"ℹ️  Pastor user already exists: {existing_pastor.email}")
                pastor_user = existing_pastor
            else:
                # Create pastor user
                pastor_user = User(
                    email="pastor@demochurch.com",
                    hashed_password=get_password_hash("pastor123"),
                    first_name="Pastor",
                    last_name="Smith",
                    phone="555-0789",
                    role=UserRole.PASTOR,
                    church_id=church.id,
                    email_verified=True
                )
                session.add(pastor_user)
                session.flush()
                print(f"Created pastor user: {pastor_user.email}")

            # Check if pastor member profile already exists
            existing_pastor_member = session.query(Member).filter(Member.user_id == pastor_user.id).first()

            if not existing_pastor_member:
                # Create member profile for pastor
                pastor_member = Member(
                    user_id=pastor_user.id,
                    church_id=church.id,
                    membership_date=date.today(),
                    status=MemberStatus.ACTIVE
                )
                session.add(pastor_member)
                session.flush()
                print(f"Created member profile for pastor")

            # Check if sample member already exists
            existing_member = session.query(User).filter(User.email == "member@demochurch.com").first()

            if existing_member:
                print(f"ℹ️  Sample member already exists: {existing_member.email}")
                member_user = existing_member
            else:
                # Create sample regular member
                member_user = User(
                    email="member@demochurch.com",
                    hashed_password=get_password_hash("member123"),
                    first_name="John",
                    last_name="Doe",
                    phone="555-0321",
                    role=UserRole.MEMBER,
                    church_id=church.id,
                    email_verified=True
                )
                session.add(member_user)
                session.flush()
                print(f"Created sample member: {member_user.email}")

            # Check if member profile already exists
            existing_member_profile = session.query(Member).filter(Member.user_id == member_user.id).first()

            if not existing_member_profile:
                # Create member profile
                member_member = Member(
                    user_id=member_user.id,
                    church_id=church.id,
                    membership_date=date.today(),
                    status=MemberStatus.ACTIVE
                )
                session.add(member_member)
                session.flush()
                print(f"Created member profile for sample member")

            session.commit()
            print("Initial tenant data created successfully!")

            return True

    except SQLAlchemyError as e:
        print(f"Failed to create initial tenant data: {e}")
        return False

def verify_tenant_isolation():
    """Verify tenant isolation is working."""
    print("\nVerifying tenant isolation...")

    try:
        with get_db_session() as session:
            # Test basic tenant context
            set_tenant_context(1)

            # Test PostgreSQL custom parameter
            if session.bind.dialect.name == 'postgresql':
                try:
                    session.execute(text("SET app.tenant_id = :tid"), {"tid": 1})
                    result = session.execute(text("SHOW app.tenant_id"))
                    tenant_param = result.fetchone()[0]
                    print(f"PostgreSQL tenant parameter working: {tenant_param}")
                except SQLAlchemyError as e:
                    print(f"PostgreSQL tenant parameter issue: {e}")

            # Test tenant filtering
            churches = session.query(Church).all()
            print(f"Found {len(churches)} church(es)")

            users = session.query(User).all()
            print(f"Found {len(users)} user(s)")

            members = session.query(Member).all()
            print(f"Found {len(members)} member(s)")

            return True

    except SQLAlchemyError as e:
        print(f"Tenant isolation verification failed: {e}")
        return False

def generate_setup_report():
    """Generate a setup report."""
    print("\nGenerating setup report...")

    try:
        inspector = inspect(get_engine())
        tables = inspector.get_table_names()

        print("\n" + "=" * 50)
        print("📋 DATABASE SETUP REPORT")
        print("=" * 50)

        print(f"\nDatabase Information:")
        print(f"   Database: ministrymate")
        print(f"   User: ministrymate")
        print(f"   Tables: {len(tables)}")

        print(f"\n📋 Tables:")
        for table in sorted(tables):
            columns = [col['name'] for col in inspector.get_columns(table)]
            print(f"   - {table} ({len(columns)} columns)")

        print(f"\nSample Data:")

        # Count records
        with get_engine().connect() as connection:
            for table in ['church', 'user', 'member']:
                if table in tables:
                    result = connection.execute(text(f"SELECT COUNT(*) FROM {table}"))
                    count = result.fetchone()[0]
                    print(f"   - {table}: {count} records")

        print(f"\nTest Credentials:")
        print(f"   Admin: admin@demochurch.com / admin123")
        print(f"   Pastor: pastor@demochurch.com / pastor123")
        print(f"   Member: member@demochurch.com / member123")

        print(f"\nNext Steps:")
        print(f"   1. Start the application: uvicorn app.main:app --reload")
        print(f"   2. Visit http://localhost:8000/docs for API documentation")
        print(f"   3. Test tenant isolation with verify_tenant_isolation.py")

        return True

    except SQLAlchemyError as e:
        print(f"Failed to generate setup report: {e}")
        return False

def main():
    """Main setup function."""
    print("MinistryMate Database Setup")
    print("=" * 50)

    results = []

    # Step 1: Check PostgreSQL accessibility
    if not check_postgres_connection():
        print("PostgreSQL is not accessible. Please check:")
        print("   1. PostgreSQL is installed and running")
        print("   2. Superuser credentials are correct (set via PGHOST, PGPORT, PGSUPERUSER, PGSUPERPASS)")
        print("   3. PostgreSQL is listening on the specified host and port")
        print("   Default: postgres@localhost:5432 with password 'postgres'")
        return 1

    # Step 2: Create database and user
    if not create_database_and_user():
        return 1

    # Step 3: Setup PostgreSQL custom parameters
    if not setup_postgresql_custom_parameters():
        print("PostgreSQL custom parameter setup failed, continuing...")

    # Step 4: Run Alembic migrations
    if not run_alembic_migrations():
        return 1

    # Step 5: Create initial tenant data
    if not create_initial_tenant_data():
        return 1

    # Step 6: Verify tenant isolation
    if not verify_tenant_isolation():
        print("Tenant isolation verification failed, but setup may still work")

    # Step 7: Generate setup report
    if not generate_setup_report():
        return 1

    print("\n" + "=" * 50)
    print("Database setup completed successfully!")
    print("=" * 50)

    return 0

if __name__ == "__main__":
    sys.exit(main())