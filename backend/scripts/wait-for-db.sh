#!/bin/bash

# Database readiness verification script for MinistryMate application
# Waits for PostgreSQL to be ready before running migrations

set -e

# Default values
MAX_RETRIES=30
RETRY_INTERVAL=2
DB_HOST=${DB_HOST:-postgres}
DB_PORT=${DB_PORT:-5432}
DB_USER=${DB_USER:-ministrymate}
DB_PASSWORD=${DB_PASSWORD:-ministrymate123}
DB_NAME=${DB_NAME:-ministrymate}

echo "Waiting for PostgreSQL to be ready at ${DB_HOST}:${DB_PORT}..."

# Function to check if PostgreSQL is ready
check_postgres_ready() {
    pg_isready -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -q
}

# Function to check if database exists and is accessible
check_database_accessible() {
    PGPASSWORD="$DB_PASSWORD" psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c "SELECT 1;" -q > /dev/null 2>&1
}

# Wait for PostgreSQL service to be ready
retry_count=0
while [ $retry_count -lt $MAX_RETRIES ]; do
    if check_postgres_ready; then
        echo "PostgreSQL service is ready!"
        break
    fi

    retry_count=$((retry_count + 1))
    echo "Attempt $retry_count/$MAX_RETRIES: PostgreSQL not ready yet..."
    sleep $RETRY_INTERVAL
done

if [ $retry_count -eq $MAX_RETRIES ]; then
    echo "Error: PostgreSQL service did not become ready within $((MAX_RETRIES * RETRY_INTERVAL)) seconds"
    exit 1
fi

# Wait for database to be accessible
retry_count=0
while [ $retry_count -lt $MAX_RETRIES ]; do
    if check_database_accessible; then
        echo "Database '$DB_NAME' is accessible!"
        break
    fi

    retry_count=$((retry_count + 1))
    echo "Attempt $retry_count/$MAX_RETRIES: Database '$DB_NAME' not accessible yet..."
    sleep $RETRY_INTERVAL
done

if [ $retry_count -eq $MAX_RETRIES ]; then
    echo "Error: Database '$DB_NAME' did not become accessible within $((MAX_RETRIES * RETRY_INTERVAL)) seconds"
    exit 1
fi

# Verify database has proper tables (check if alembic_version table exists)
if PGPASSWORD="$DB_PASSWORD" psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c "SELECT table_name FROM information_schema.tables WHERE table_name = 'alembic_version';" -t | grep -q "alembic_version"; then
    echo "Database schema is initialized (alembic_version table found)"
else
    echo "Database schema needs initialization (alembic_version table not found)"
fi

echo "PostgreSQL database is ready for migrations!"