# Utility Scripts

Helper scripts for database management and other tasks.

## Database Initialization

### Linux/Mac
```bash
chmod +x init_db.sh
./init_db.sh
```

### Windows
```cmd
init_db.bat
```

## Manual Database Commands

### Create a new migration
```bash
cd backend
alembic revision --autogenerate -m "Description of changes"
```

### Apply migrations
```bash
cd backend
alembic upgrade head
```

### Rollback migration
```bash
cd backend
alembic downgrade -1
```

### View migration history
```bash
cd backend
alembic history
```

### View current revision
```bash
cd backend
alembic current
```

## Prerequisites

1. Ensure PostgreSQL is running
2. Create the database if it doesn't exist:
   ```sql
   CREATE DATABASE newsapp;
   ```
3. Update `.env` file with correct database credentials
4. Install Python dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
