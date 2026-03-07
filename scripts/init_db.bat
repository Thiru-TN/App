@echo off
REM Database initialization script for Windows

echo Initializing database...

REM Navigate to backend directory
cd /d "%~dp0..\backend"

REM Check if .env file exists
if not exist "..\\.env" (
    echo Error: .env file not found. Please create it from .env.example
    exit /b 1
)

REM Generate initial migration
echo Generating initial migration...
alembic revision --autogenerate -m "Initial migration"

REM Apply migrations
echo Applying migrations...
alembic upgrade head

echo Database initialization complete!
