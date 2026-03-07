#!/bin/bash
# Database initialization script

echo "Initializing database..."

# Navigate to backend directory
cd "$(dirname "$0")/../backend" || exit

# Check if .env file exists
if [ ! -f "../.env" ]; then
    echo "Error: .env file not found. Please create it from .env.example"
    exit 1
fi

# Generate initial migration
echo "Generating initial migration..."
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
echo "Applying migrations..."
alembic upgrade head

echo "Database initialization complete!"
