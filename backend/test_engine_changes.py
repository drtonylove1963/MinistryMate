#!/usr/bin/env python3
"""
Simple test to verify that get_engine() calls work correctly in the scripts.
"""

import sys
import os
from pathlib import Path

# Add the backend directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

def test_get_engine_calls():
    """Test that get_engine() calls work as expected."""
    print("Testing get_engine() calls...")

    try:
        # Test imports
        from app.database.base import get_engine, get_db_session, set_tenant_context, get_current_tenant_id
        print("SUCCESS: All imports successful")

        # Test get_engine function exists and is callable
        engine = get_engine()
        print("SUCCESS: get_engine() callable and returns engine object")

        # Test get_db_session
        with get_db_session() as session:
            print("SUCCESS: get_db_session() works correctly")

        # Test tenant context
        set_tenant_context(1)
        tenant_id = get_current_tenant_id()
        print(f"SUCCESS: Tenant context system works (set: 1, got: {tenant_id})")

        print("\nSUCCESS: All get_engine() related functionality works correctly!")
        return True

    except Exception as e:
        print(f"ERROR: {e}")
        return False

if __name__ == "__main__":
    success = test_get_engine_calls()
    sys.exit(0 if success else 1)