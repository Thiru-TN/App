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
└── utils/         # Utility functions
```
