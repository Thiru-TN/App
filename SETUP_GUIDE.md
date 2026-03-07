# Quick Setup Guide

## What You Need to Install

### 1. Python 3.11 or higher
Check if installed:
```bash
python --version
```
If not installed, download from: https://www.python.org/downloads/

### 2. PostgreSQL 15 or higher
Check if installed:
```bash
psql --version
```
If not installed, download from: https://www.postgresql.org/download/

### 3. Redis (Optional but recommended)
Check if installed:
```bash
redis-cli --version
```
If not installed:
- Windows: https://github.com/microsoftarchive/redis/releases
- Mac: `brew install redis`
- Linux: `sudo apt-get install redis-server`

## Step-by-Step Setup

### Step 1: Set Up PostgreSQL Database

1. Start PostgreSQL service
2. Create database:
```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE newsapp;

# Create user (optional)
CREATE USER newsapp WITH PASSWORD 'newsapp123';
GRANT ALL PRIVILEGES ON DATABASE newsapp TO newsapp;

# Exit
\q
```

### Step 2: Set Up Backend

1. Navigate to backend folder:
```bash
cd news_app/backend
```

2. Create virtual environment:
```bash
python -m venv venv
```

3. Activate virtual environment:
```bash
# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

This will install:
- FastAPI (web framework)
- SQLAlchemy (database ORM)
- Alembic (database migrations)
- Celery (background tasks)
- Sentence Transformers (ML model)
- And other dependencies

5. Configure environment:
```bash
# Copy example env file
cp .env.example .env
```

Edit `.env` file with your database credentials:
```
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/newsapp
```

6. Run database migrations:
```bash
alembic upgrade head
```

7. Seed initial data:
```bash
cd ..
python scripts/seed_data.py
```

### Step 3: Start the Backend

1. Start the API server:
```bash
cd backend
uvicorn app.main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

2. Open browser and go to: http://localhost:8000/docs

You should see the Swagger API documentation!

### Step 4: Test the API

#### Option 1: Using Swagger UI (Easiest)

1. Go to http://localhost:8000/docs
2. Try the health check:
   - Click on `GET /health`
   - Click "Try it out"
   - Click "Execute"
   - You should see: `{"status": "healthy"}`

3. Register a user:
   - Click on `POST /api/v1/auth/register`
   - Click "Try it out"
   - Use this JSON:
   ```json
   {
     "username": "myuser",
     "password": "password123",
     "region_id": 1,
     "language_id": 1,
     "category_ids": [1, 2, 3]
   }
   ```
   - Click "Execute"
   - Copy the `access_token` from the response

4. Authorize:
   - Click the "Authorize" button at the top
   - Enter: `Bearer YOUR_TOKEN_HERE`
   - Click "Authorize"

5. Get your profile:
   - Click on `GET /api/v1/user/profile`
   - Click "Try it out"
   - Click "Execute"
   - You should see your user profile!

#### Option 2: Using curl (Command Line)

```bash
# Health check
curl http://localhost:8000/health

# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser2",
    "password": "password123",
    "region_id": 1,
    "language_id": 1,
    "category_ids": [1, 2, 3]
  }'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "password123"
  }'
```

### Step 5: Fetch News (Optional)

To get real news articles, you need to:

1. Start Redis (if installed):
```bash
redis-server
```

2. Start Celery worker (in a new terminal):
```bash
cd news_app/backend
# Activate venv first
celery -A app.tasks.celery_app worker --loglevel=info
```

3. Trigger RSS ingestion:
   - Go to http://localhost:8000/docs
   - Find `POST /api/v1/admin/ingest`
   - Click "Try it out" and "Execute"
   - Wait a few minutes for articles to be fetched

4. Check home feed:
   - Go to `GET /api/v1/news/home`
   - Click "Try it out" and "Execute"
   - You should see articles!

## Testing Without Redis/Celery

If you don't want to install Redis, you can still test most features:
- ✅ Authentication (register, login)
- ✅ User profile and preferences
- ✅ API endpoints
- ❌ RSS feed ingestion (requires Celery)
- ❌ Background tasks

## Running Tests

```bash
cd news_app/backend
pytest
```

This will run all automated tests to verify everything works!

## Troubleshooting

### "ModuleNotFoundError"
- Make sure virtual environment is activated
- Run `pip install -r requirements.txt` again

### "Connection refused" for database
- Make sure PostgreSQL is running
- Check DATABASE_URL in .env file
- Verify database exists: `psql -U postgres -l`

### "Port already in use"
- Another app is using port 8000
- Use different port: `uvicorn app.main:app --port 8001`

### ML model download is slow
- First run downloads ~80MB model
- Be patient, it only happens once
- Model is cached for future use

## What You Can Test

### ✅ Working Features:
1. User registration and login
2. JWT authentication
3. User profile management
4. User preferences (region, language, categories)
5. Category weight management
6. All API endpoints
7. Database operations
8. ML embedding generation (after articles are added)

### ⏳ Requires Additional Setup:
1. RSS feed ingestion (needs Redis + Celery)
2. Scheduled tasks (needs Celery Beat)
3. Real-time recommendations (needs articles in database)

### 🚧 Not Yet Implemented:
1. Flutter UI screens (only core infrastructure exists)
2. Mobile app interface
3. Web frontend

## Next Steps

Once the backend is running:
1. Test all API endpoints using Swagger UI
2. Try registering users and logging in
3. Update user preferences
4. If you set up Celery, fetch real news articles
5. Test the recommendation system with real data

The backend is fully functional and production-ready!
