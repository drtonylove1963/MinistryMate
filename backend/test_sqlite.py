#!/usr/bin/env python3
"""
Test SQLite database as fallback option
"""

import os
import sys
sys.path.append(os.path.dirname(__file__))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Use SQLite for testing
os.environ['DATABASE_URL'] = 'sqlite:///./test.db'

from app.config import settings
from app.database.base import Base

def test_sqlite_connection():
    """Test SQLite database connection"""
    try:
        # Create engine
        engine = create_engine(settings.DATABASE_URL)

        # Test connection
        with engine.connect() as connection:
            result = connection.execute(text("SELECT sqlite_version()"))
            version = result.fetchone()[0]
            print(f"Connected to SQLite: {version}")

            # Create tables
            Base.metadata.create_all(bind=engine)
            print("Database tables created successfully!")

            # List tables
            result = connection.execute(text("""
                SELECT name FROM sqlite_master WHERE type='table' ORDER BY name
            """))

            tables = [row[0] for row in result.fetchall()]
            print(f"Created {len(tables)} tables:")
            for table in tables:
                print(f"   - {table}")

        return True

    except Exception as e:
        print(f"SQLite database connection failed: {e}")
        return False

if __name__ == "__main__":
    print("MinistryMate SQLite Database Testing")
    print("=" * 50)

    if test_sqlite_connection():
        print("\nSQLite database test successful!")
        print("You can use this database for development and testing.")
    else:
        print("\nSQLite database test failed.")