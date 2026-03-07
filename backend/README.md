# News Aggregation API - Backend

FastAPI backend with ML-powered news recommendations.

## Setup

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. Run database migrations:
```bash
alembic upgrade head
```

5. Start the server:
```bash
python -m app.main
# Or with uvicorn:
uvicorn app.main:app --reload
```

## Running Celery Worker

Start Celery worker for background tasks:
```bash
celery -A app.tasks.celery_app worker --loglevel=info
```

Start Celery Beat for scheduled tasks:
```bash
celery -A app.tasks.celery_app beat --loglevel=info
```

Or run both together:
```bash
celery -A app.tasks.celery_app worker --beat --loglevel=info
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
app/
├── core/          # Core configuration and dependencies
├── models/        # SQLAlchemy models
├── schemas/       # Pydantic schemas
├── api/           # API endpoints
├── services/      # Business logic
├── ml/            # Machine learning components
├── ingestion/     # RSS feed ingestion
├── tasks/         # Celery tasks
└── utils/         # Utility functions
```

## Available Endpoints

### Authentication
- POST /api/v1/auth/register - Register new user
- POST /api/v1/auth/login - Login user

### Admin
- POST /api/v1/admin/ingest - Trigger RSS feed ingestion
- GET /api/v1/admin/ingest/status - Get ingestion status
- POST /api/v1/admin/cleanup-exclusions - Cleanup expired exclusions
- GET /api/v1/admin/tasks/{task_id} - Get task status

## Scheduled Tasks

- RSS Feed Ingestion: Every 30 minutes
- Cleanup Exclusions: Every 24 hours
