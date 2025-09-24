#!/usr/bin/env python3
"""
Minimal database connection test
"""

import os
os.environ['DATABASE_URL'] = 'postgresql://ministrymate_user:ministrymate_password@localhost:5432/ministrymate'

from sqlalchemy import create_engine, text

try:
    engine = create_engine(os.environ['DATABASE_URL'])
    with engine.connect() as conn:
        result = conn.execute(text("SELECT version()"))
        version = result.fetchone()[0]
        print(f"Connected successfully to PostgreSQL: {version}")
except Exception as e:
    print(f"Connection failed: {e}")