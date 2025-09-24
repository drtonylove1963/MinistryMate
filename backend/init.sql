-- Initialize MinistryMate Database
-- This script runs when the database is first created

-- Set up database extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Verify connection
SELECT 'Database initialized successfully' as message;
