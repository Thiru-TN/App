# News Aggregation App

A full-stack news aggregation application with ML-powered personalized recommendations.

## Features

- **Personalized Recommendations**: ML-based content recommendations using Sentence Transformers
- **RSS Feed Ingestion**: Automatic fetching from major news sources (CNN, BBC, TechCrunch, etc.)
- **User Interactions**: Like, save, and mark articles as not interested
- **Category Weights**: Dynamic adjustment based on user behavior
- **Top News Ranking**: Engagement-based article ranking
- **Search**: Full-text search with category filters
- **Multi-platform**: Flutter app for Android, iOS, and Web

## Architecture

### Backend
- **Framework**: FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Cache/Queue**: Redis + Celery for background tasks
- **ML**: Sentence Transformers (all-MiniLM-L6-v2)
- **Authentication**: JWT tokens

### Frontend
- **Framework**: Flutter
- **State Management**: Provider
- **HTTP Client**: Dio with interceptors
- **Storage**: flutter_secure_storage + shared_preferences

## Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Flutter 3.0+ (for frontend)
- Docker & Docker Compose (optional)

### Backend Setup

1. **Clone and navigate to backend**
```bash
cd backend
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your database credentials
```

5. **Run database migrations**
```bash
alembic upgrade head
```

6. **Seed initial data**
```bash
python ../scripts/seed_data.py
```

7. **Start the server**
```bash
uvicorn app.main:app --reload
```

8. **Start Celery worker (in separate terminal)**
```bash
celery -A app.tasks.celery_app worker --loglevel=info
```

9. **Start Celery beat (in separate terminal)**
```bash
celery -A app.tasks.celery_app beat --loglevel=info
```

### Using Docker

```bash
cd docker
docker-compose up -d
```

### Frontend Setup

1. **Navigate to frontend**
```bash
cd frontend/news_app_frontend
```

2. **Install dependencies**
```bash
flutter pub get
```

3. **Run the app**
```bash
# For web
flutter run -d chrome

# For Android
flutter run -d android

# For iOS
flutter run -d ios
```

## Testing

### Backend Tests
```bash
cd backend
pytest
```

### Test Coverage
- Authentication (register, login, protected endpoints)
- News feed (home, top, search, saved, liked)
- Interactions (like, save, not interested, undo)
- RSS ingestion (parsing, deduplication, storage)

See [TESTING.md](TESTING.md) for complete testing checklist.

## API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Default Test User

After running the seed script:
- **Username**: testuser
- **Password**: password123

## Project Structure

```
news_app/
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── api/         # API endpoints
│   │   ├── core/        # Configuration
│   │   ├── models/      # Database models
│   │   ├── schemas/     # Pydantic schemas
│   │   ├── services/    # Business logic
│   │   ├── ml/          # ML components
│   │   ├── ingestion/   # RSS ingestion
│   │   └── tasks/       # Celery tasks
│   ├── tests/           # Backend tests
│   └── alembic/         # Database migrations
├── frontend/            # Flutter frontend
│   └── news_app_frontend/
│       └── lib/
│           ├── core/    # Constants, theme, utils
│           ├── data/    # Models, repositories, providers
│           ├── services/# API services
│           ├── widgets/ # Reusable widgets
│           └── screens/ # App screens
├── docker/              # Docker configuration
└── scripts/             # Utility scripts
```

## Key Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login user

### News
- `GET /api/v1/news/home` - Personalized home feed
- `GET /api/v1/news/top` - Top news with filters
- `GET /api/v1/news/search` - Search articles
- `GET /api/v1/news/saved` - Saved articles
- `GET /api/v1/news/liked` - Liked articles

### Interactions
- `POST /api/v1/interactions` - Record interaction
- `DELETE /api/v1/interactions/{article_id}/{type}` - Undo interaction
- `GET /api/v1/interactions/check/{article_id}` - Check interaction

### User
- `GET /api/v1/user/profile` - Get user profile
- `GET /api/v1/user/preferences` - Get preferences
- `PUT /api/v1/user/preferences` - Update preferences

### Admin
- `POST /api/v1/admin/ingest` - Trigger RSS ingestion
- `GET /api/v1/admin/ingest/status` - Get ingestion status

## Configuration

### Environment Variables

See `.env.example` for all available configuration options.

Key variables:
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `SECRET_KEY` - JWT secret key
- `EMBEDDING_MODEL` - Sentence transformer model name
- `RSS_FETCH_INTERVAL_MINUTES` - RSS fetch frequency

### RSS Feeds

Configure RSS feeds in `backend/app/ingestion/rss_feeds.py`.

Default sources:
- CNN
- BBC
- TechCrunch
- Times of India
- The Hindu

## ML System

The recommendation system uses:
1. **Sentence Transformers** for generating embeddings
2. **Cosine Similarity** for ranking articles
3. **Category Weights** that adjust based on user interactions
4. **User Embeddings** that evolve with user behavior

### How It Works

1. Articles are embedded when ingested
2. User embeddings are created from liked articles
3. Recommendations are generated by comparing user embedding with article embeddings
4. Category weights influence the final ranking
5. User embeddings update automatically when users interact with articles

## Scheduled Tasks

- **RSS Ingestion**: Every 30 minutes
- **Cleanup Exclusions**: Every 24 hours

## Troubleshooting

### Database Connection Error
- Ensure PostgreSQL is running
- Check DATABASE_URL in .env
- Verify database exists: `CREATE DATABASE newsapp;`

### Redis Connection Error
- Ensure Redis is running
- Check REDIS_URL in .env

### Celery Not Processing Tasks
- Ensure Redis is running
- Check Celery worker logs
- Verify CELERY_BROKER_URL in .env

### ML Model Download Issues
- First run downloads the model (~80MB)
- Ensure internet connection
- Model is cached after first download

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions, please open an issue on GitHub.
