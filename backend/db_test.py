#!/usr/bin/env python3
"""
Simple database testing script for MinistryMate
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

# Set database URL directly to override any configuration issues
os.environ['DATABASE_URL'] = 'sqlite:///./ministrymate.db'

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.database.base import Base

def test_database_connection():
    """Test database connection and list tables"""
    try:
        # Create engine
        engine = create_engine(settings.DATABASE_URL)

        # Test connection
        with engine.connect() as connection:
            if 'sqlite' in str(engine.url):
                result = connection.execute(text("SELECT sqlite_version()"))
                version = result.fetchone()[0]
                print(f"Connected to SQLite: {version}")
            else:
                result = connection.execute(text("SELECT version()"))
                version = result.fetchone()[0]
                print(f"Connected to PostgreSQL: {version}")

            # List tables
            if 'sqlite' in str(engine.url):
                result = connection.execute(text("""
                    SELECT name FROM sqlite_master WHERE type='table' ORDER BY name
                """))
            else:
                result = connection.execute(text("""
                    SELECT table_name
                    FROM information_schema.tables
                    WHERE table_schema = 'public'
                    ORDER BY table_name
                """))

            tables = [row[0] for row in result.fetchall()]
            print(f"Found {len(tables)} tables:")
            for table in tables:
                print(f"   - {table}")

            # Create tables first if they don't exist
            Base.metadata.create_all(bind=engine)

            # Show row counts
            print("\nTable Statistics:")
            for table in tables:
                try:
                    result = connection.execute(text(f"SELECT COUNT(*) FROM {table}"))
                    count = result.fetchone()[0]
                    print(f"   {table}: {count} rows")
                except Exception as e:
                    print(f"   {table}: Error counting - {e}")

    except Exception as e:
        print(f"Database connection failed: {e}")
        return False

    return True

def create_sample_data():
    """Create sample data for testing"""
    try:
        engine = create_engine(settings.DATABASE_URL)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        session = SessionLocal()

        print("\nCreating sample data...")

        # Create church
        from app.models.church import Church
        church = Church(
            name="Test Church",
            subdomain="testchurch",
            description="A test church for development",
            address="123 Test Street",
            city="Test City",
            state="TS",
            postal_code="12345",
            phone="555-0123",
            email="test@church.com",
            max_members=100,
            tenant_id=1
        )
        session.add(church)
        session.flush()

        # Create user
        from app.models.user import User, UserRole
        from app.core.security import get_password_hash

        user = User(
            email="admin@testchurch.com",
            hashed_password=get_password_hash("admin123"),
            first_name="Admin",
            last_name="User",
            phone="555-0456",
            role=UserRole.CHURCH_ADMIN,
            church_id=church.id,
            email_verified=True,
            tenant_id=church.id
        )
        session.add(user)
        session.flush()

        # Create member
        from app.models.member import Member, MemberStatus
        from datetime import date

        member = Member(
            user_id=user.id,
            church_id=church.id,
            membership_date=date.today(),
            status=MemberStatus.ACTIVE,
            tenant_id=church.id
        )
        session.add(member)

        session.commit()
        print("Sample data created successfully!")
        print(f"   Church ID: {church.id}")
        print(f"   User ID: {user.id}")
        print(f"   Member ID: {member.id}")

        session.close()

    except Exception as e:
        print(f"Failed to create sample data: {e}")
        return False

    return True

def test_api_endpoints():
    """Test basic API endpoints"""
    import requests
    import json

    print("\nTesting API endpoints...")

    # Test health check
    try:
        response = requests.get("http://localhost:8000/")
        if response.status_code == 200:
            print("Root endpoint works")
        else:
            print(f"Root endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"Cannot connect to API: {e}")
        print("   Make sure the API is running: uvicorn app.main:app --reload")
        return False

    # Test church registration
    try:
        church_data = {
            "church_name": "API Test Church",
            "subdomain": "apitest",
            "admin_email": "admin@apitest.com",
            "admin_password": "SecurePassword123",
            "admin_first_name": "API",
            "admin_last_name": "Admin"
        }

        response = requests.post("http://localhost:8000/api/v1/auth/register-church", json=church_data)
        if response.status_code == 200:
            print("Church registration works")
            data = response.json()
            print(f"   Church ID: {data.get('church_id')}")
        else:
            print(f"Church registration: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"Church registration test failed: {e}")

    return True

def main():
    """Main testing function"""
    print("MinistryMate Database Testing")
    print("=" * 50)

    # Test 1: Database Connection
    if not test_database_connection():
        return

    # Test 2: Create Sample Data
    create_sample_data()

    # Test 3: API Endpoints
    test_api_endpoints()

    print("\n" + "=" * 50)
    print("Testing complete!")
    print("\nNext steps:")
    print("1. Start the API: uvicorn app.main:app --reload")
    print("2. Visit http://localhost:8000/docs for API documentation")
    print("3. Use a GUI tool like DBeaver to explore the database")

if __name__ == "__main__":
    main()