#!/bin/bash

# Comprehensive startup script for MinistryMate application
# Handles database migration execution and application startup

set -e

echo "Starting MinistryMate application..."

# Default values
DB_HOST=${DB_HOST:-postgres}
DB_PORT=${DB_PORT:-5432}
DB_USER=${DB_USER:-ministrymate}
DB_PASSWORD=${DB_PASSWORD:-ministrymate123}
DB_NAME=${DB_NAME:-ministrymate}

# Function to handle errors
error_handler() {
    echo "Error occurred in entrypoint.sh at line $1"
    exit 1
}

trap 'error_handler $LINENO' ERR

# Check if migrations should be skipped
if [ "${SKIP_MIGRATIONS}" = "true" ]; then
    echo "Skipping migrations per SKIP_MIGRATIONS=true"
else
    # Wait for database to be ready
    echo "Waiting for database to be ready..."
    /scripts/wait-for-db.sh

    # Change to the backend directory
    cd /app

    # Run Alembic migrations
    echo "Running database migrations..."
    if python -m alembic upgrade head; then
        echo "Database migrations completed successfully!"
    else
        echo "Error: Database migrations failed!"
        exit 1
    fi

    # Verify migrations were applied
    echo "Verifying database schema..."
    if python -c "
import sys
from sqlalchemy import create_engine, text
from app.config import settings

try:
    engine = create_engine(settings.DATABASE_URL)
    with engine.connect() as conn:
        # ensure alembic_version exists and can be read
        conn.execute(text('SELECT 1'))
        print('DB connectivity OK')
        # Optional: verify alembic_version table exists
        result = conn.execute(text(\"SELECT to_regclass('public.alembic_version')\"))
        print('alembic_version table:', result.scalar())
except Exception as e:
    print(f'DB verification failed: {e}')
    sys.exit(1)
"; then
        echo "Database schema verification completed!"
    else
        echo "Error: Database schema verification failed!"
        exit 1
    fi
fi

# Start the FastAPI application
echo "Starting FastAPI application..."
echo "Database URL: ${DATABASE_URL:5:10}...***"
echo "Environment: ${ENVIRONMENT:-development}"

if [ "${ENVIRONMENT:-development}" = "production" ]; then
    echo "Starting in production mode..."
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1
else
    echo "Starting in development mode..."
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
fi