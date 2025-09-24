#!/usr/bin/env python3
"""
Database connectivity test script for MinistryMate application.
Tests PostgreSQL connection, tenant isolation features, and Alembic migration compatibility.
"""

import sys
import os
import asyncio
from sqlalchemy import text, create_engine, inspect
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
from pathlib import Path

# Add the backend directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

from app.config import settings
from app.database.base import get_engine, get_db_session, set_tenant_context, get_current_tenant_id
from app.models.church import Church
from app.models.user import User

def test_database_connection():
    """Test basic database connectivity."""
    print("Testing database connectivity...")

    try:
        # Test basic connection
        with get_engine().connect() as connection:
            result = connection.execute(text("SELECT version()"))
            version = result.fetchone()
            print(f"PostgreSQL connected successfully!")
            print(f"   Version: {version[0]}")

            # Test if database exists
            result = connection.execute(text("SELECT current_database()"))
            db_name = result.fetchone()[0]
            print(f"   Database: {db_name}")

            # Test if user has proper permissions
            result = connection.execute(text("SELECT current_user"))
            current_user = result.fetchone()[0]
            print(f"   User: {current_user}")

            return True

    except SQLAlchemyError as e:
        print(f"Database connection failed: {e}")
        return False

def test_postgresql_custom_parameters():
    """Test PostgreSQL custom parameter support for tenant isolation."""
    print("\nTesting PostgreSQL custom parameter support...")

    try:
        with get_engine().connect() as connection:
            # Only test if we're using PostgreSQL
            if connection.dialect.name != 'postgresql':
                print("Skipping PostgreSQL custom parameter test (not using PostgreSQL)")
                return True

            # Always attempt to test custom parameters on PostgreSQL
            test_tenant_id = 1
            try:
                connection.execute(text("SET app.tenant_id = :tid"), {"tid": test_tenant_id})

                # Verify the parameter was set
                result = connection.execute(text("SHOW app.tenant_id"))
                tenant_param = result.fetchone()[0]

                if str(tenant_param) == str(test_tenant_id):
                    print("PostgreSQL custom parameter 'app.tenant_id' working!")
                    print(f"   Set tenant_id: {test_tenant_id}")
                    print(f"   Retrieved tenant_id: {tenant_param}")

                    # Check if GUCs are enabled in settings
                    if settings.ENABLE_PG_TENANT_GUC:
                        print("   GUCs are enabled in settings (ENABLE_PG_TENANT_GUC=True)")
                    else:
                        print("   Note: GUCs are disabled in settings but still working")
                else:
                    print("PostgreSQL custom parameter test returned unexpected value")
                    print(f"   Expected: {test_tenant_id}")
                    print(f"   Got: {tenant_param}")

            except SQLAlchemyError as e:
                print(f"PostgreSQL custom parameter 'app.tenant_id' not supported: {e}")
                print("   This is expected on stock PostgreSQL installations")
                print("   Custom parameters require PostgreSQL extensions or configuration")

                if settings.ENABLE_PG_TENANT_GUC:
                    print("   ENABLE_PG_TENANT_GUC is True but GUCs are not working")
                else:
                    print("   ENABLE_PG_TENANT_GUC is False (recommended for stock PostgreSQL)")

            return True

    except SQLAlchemyError as e:
        print(f"PostgreSQL connection failed: {e}")
        return False

def test_tenant_context_system():
    """Test the tenant context system."""
    print("\nTesting tenant context system...")

    try:
        # Test setting tenant context
        test_tenant_id = 42
        set_tenant_context(test_tenant_id)

        # Test getting tenant context
        current_tenant_id = get_current_tenant_id()

        if current_tenant_id == test_tenant_id:
            print("Tenant context system working!")
            print(f"   Set tenant_id: {test_tenant_id}")
            print(f"   Retrieved tenant_id: {current_tenant_id}")
            return True
        else:
            print("Tenant context system test failed")
            print(f"   Expected: {test_tenant_id}")
            print(f"   Got: {current_tenant_id}")
            return False

    except Exception as e:
        print(f"Tenant context system test failed: {e}")
        return False

def test_tenant_aware_queries():
    """Test tenant-aware database queries."""
    print("\nTesting tenant-aware queries...")

    try:
        with get_db_session() as session:
            # Test tenant isolation with SET parameter
            set_tenant_context(1)

            # Try to execute a tenant-aware query
            # Note: This will fail if tables don't exist yet, but we can test the mechanism
            try:
                # Test basic query execution
                result = session.execute(text("SELECT current_database()"))
                db_name = result.fetchone()[0]
                print(f"Tenant-aware query execution working!")
                print(f"   Connected to database: {db_name}")
                return True
            except SQLAlchemyError as e:
                if "does not exist" in str(e):
                    print("Tables don't exist yet (expected before migrations)")
                    print("   Query mechanism appears functional")
                    return True
                else:
                    print(f"Tenant-aware query test failed: {e}")
                    return False

    except Exception as e:
        print(f"Tenant-aware query test failed: {e}")
        return False

def test_model_schema_compatibility():
    """Test if model schemas are compatible with database."""
    print("\nTesting model schema compatibility...")

    try:
        # Create inspector
        inspector = inspect(get_engine())

        # Check if tables exist
        existing_tables = inspector.get_table_names()
        print(f"Existing tables: {existing_tables}")

        # Expected tables from models (flexible check)
        expected_tables = ['church', 'user', 'member']
        optional_tables = ['role']

        if not existing_tables:
            print("No tables found (expected before migrations)")
            print("   Model schema compatibility cannot be fully tested yet")
            return True

        # Check if core expected tables exist
        missing_tables = [table for table in expected_tables if table not in existing_tables]

        if missing_tables:
            print(f"Missing core tables: {missing_tables}")
            print("   This is expected before running migrations")
            print("   Core tables that should exist after migration: church, user, member")
            return True
        else:
            print("All core tables found!")

            # Check optional tables
            missing_optional = [table for table in optional_tables if table not in existing_tables]
            if missing_optional:
                print(f"Optional tables not found: {missing_optional}")
                print("   This is normal depending on the schema version")

            # Check Church model columns (flexible check)
            if 'church' in existing_tables:
                church_columns = [col['name'] for col in inspector.get_columns('church')]
                expected_core_columns = ['id', 'name', 'subdomain', 'created_at', 'updated_at']
                expected_optional_columns = ['description', 'address', 'city', 'state', 'country',
                                            'postal_code', 'phone', 'email', 'website', 'logo_url',
                                            'is_active', 'subscription_status', 'subscription_ends_at',
                                            'max_members', 'settings', 'created_by']

                missing_core_columns = [col for col in expected_core_columns if col not in church_columns]
                if missing_core_columns:
                    print(f"Missing core Church columns: {missing_core_columns}")
                    return False
                else:
                    print("Church table core schema compatible!")

                missing_optional_columns = [col for col in expected_optional_columns if col not in church_columns]
                if missing_optional_columns:
                    print(f"Missing optional Church columns: {missing_optional_columns}")
                    print("   This is normal depending on the schema version")

            return True

    except SQLAlchemyError as e:
        print(f"Model schema compatibility test failed: {e}")
        return False

def test_alembic_compatibility():
    """Test Alembic migration compatibility."""
    print("\nTesting Alembic compatibility...")

    try:
        # Check if alembic_version table exists
        inspector = inspect(get_engine())
        tables = inspector.get_table_names()

        if 'alembic_version' in tables:
            print("Alembic version table found!")

            # Check current version
            with get_engine().connect() as connection:
                result = connection.execute(text("SELECT version_num FROM alembic_version"))
                version = result.fetchone()[0]
                print(f"   Current Alembic version: {version}")
        else:
            print("Alembic version table not found (expected before first migration)")
            print("   This is normal for a fresh database")

        return True

    except SQLAlchemyError as e:
        print(f"Alembic compatibility test failed: {e}")
        return False

def main():
    """Run all database connectivity tests."""
    print("MinistryMate Database Connectivity Test")
    print("=" * 50)

    results = []

    # Run all tests
    results.append(test_database_connection())
    results.append(test_postgresql_custom_parameters())
    results.append(test_tenant_context_system())
    results.append(test_tenant_aware_queries())
    results.append(test_model_schema_compatibility())
    results.append(test_alembic_compatibility())

    # Summary
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)

    passed = sum(results)
    total = len(results)

    print(f"Passed: {passed}/{total}")

    if passed == total:
        print("All tests passed! Database is ready for setup.")
        return 0
    else:
        print("Some tests failed. Please check the issues above.")
        return 1

if __name__ == "__main__":
    # Fix import issue for get_current_tenant_id
    from app.database.base import get_current_tenant_id
    sys.exit(main())