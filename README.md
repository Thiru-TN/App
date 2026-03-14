# News Aggregation App

A full-stack personalized news aggregation app built with Flutter (web/mobile) and FastAPI.

## Features

- Personalized news feed powered by ML recommendations (cosine similarity on embeddings)
- Top news ranked by opens, likes, and saves — filterable by day, week, or month
- Like, Save, Share (copy URL), and Hide articles per user
- Theme switching: Light, Dark, System — with 8 accent color options, applied immediately
- Preferences: 15 regions, 12 languages, 15 news categories — feed updates on save
- 20+ RSS sources: CNN, BBC, NYT, TechCrunch, Al Jazeera, NDTV, Reuters, and more
- Full-text search with category filters
- Interest dashboard showing category weights
- Hidden articles list with restore option
- Auth persistence across browser refreshes (JWT stored in SharedPreferences on web)
- Logout navigates back to landing page

## Tech Stack

- Backend: FastAPI, SQLAlchemy, SQLite, Sentence Transformers (all-MiniLM-L6-v2), Alembic
- Frontend: Flutter, Provider (state management), Dio (HTTP), intl, url_launcher
- Auth: JWT (python-jose), bcrypt password hashing
- ML: Cosine similarity on article and user embeddings
- Task queue: Celery + Redis (optional — app works fully without Redis)

## Running Locally

### Requirements

- Python 3.10+
- Flutter 3.x SDK
- Chrome (for web)

### Backend Setup

```bash
cd news_app/backend

# Create and activate virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Seed the database (regions, languages, categories, sources)
python seed_sqlite.py

# Create default admin user (username: Admin, password: Password123)
python create_admin.py

# Start the API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
cd news_app/frontend/news_app_frontend

# Install Flutter dependencies
flutter pub get

# Run on Chrome
flutter run -d chrome --web-port 3001
```

### Fetch Real News

```bash
# Option 1: via API (server must be running)
curl -X POST http://localhost:8000/api/v1/admin/trigger-ingestion \
  -H "Authorization: Bearer <token>"

# Option 2: run directly
cd news_app/backend
python fetch_real_news.py
```

## Default Login

- Username: Admin
- Password: Password123

## URLs

- Frontend: http://localhost:3001
- Backend API: http://localhost:8000
- Swagger docs: http://localhost:8000/docs

## Notes

- Redis and Celery are optional. The app runs fully without them — embedding updates are skipped gracefully when Redis is unavailable.
- The database file is `backend/newsapp.db` (SQLite). Delete it and re-run `seed_sqlite.py` to reset.
- On web, the auth token is stored in `SharedPreferences` so it persists across page refreshes.
