# 🚀 Quick Start (No Database Required!)

## Test the Backend API in 5 Minutes

### Step 1: Install Python Dependencies

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Use SQLite (No PostgreSQL needed!)

Edit `backend/app/core/config.py` and change the DATABASE_URL line to:
```python
DATABASE_URL: str = "sqlite:///./newsapp.db"
```

### Step 3: Set Up Database

```bash
# Still in backend folder with venv activated
alembic upgrade head
cd ..
python scripts/seed_data.py
```

### Step 4: Start the Server

```bash
cd backend
uvicorn app.main:app --reload
```

### Step 5: Test It!

Open your browser and go to: **http://localhost:8000/docs**

You'll see the Swagger UI where you can test all API endpoints!

## 🎮 Try These Features:

### 1. Health Check
- Click on `GET /health`
- Click "Try it out"
- Click "Execute"
- ✅ Should return: `{"status": "healthy"}`

### 2. Register a User
- Click on `POST /api/v1/auth/register`
- Click "Try it out"
- Paste this JSON:
```json
{
  "username": "demo",
  "password": "demo123",
  "region_id": 1,
  "language_id": 1,
  "category_ids": [1, 2, 3]
}
```
- Click "Execute"
- ✅ Copy the `access_token` from response

### 3. Authorize
- Click the green "Authorize" button at top right
- Enter: `Bearer YOUR_TOKEN_HERE` (paste your token)
- Click "Authorize"
- Click "Close"

### 4. Get Your Profile
- Click on `GET /api/v1/user/profile`
- Click "Try it out"
- Click "Execute"
- ✅ See your user profile!

### 5. Update Preferences
- Click on `PUT /api/v1/user/preferences`
- Click "Try it out"
- Try changing theme:
```json
{
  "theme_mode": "dark"
}
```
- Click "Execute"

## 🎉 What Works Without Additional Setup:

✅ User registration and authentication
✅ User profile management
✅ Preferences (theme, region, language)
✅ Category management
✅ All API endpoints
✅ Database operations

## ⚠️ What Needs Additional Setup:

❌ RSS feed ingestion (needs Redis + Celery)
❌ Real news articles (needs RSS ingestion)
❌ ML recommendations (needs articles first)

## 📱 Frontend Status:

The Flutter app has:
- ✅ Core infrastructure (API client, storage, models)
- ✅ Theme system
- ✅ Authentication service
- ❌ UI screens (not yet implemented)

To see the backend in action, use the Swagger UI at http://localhost:8000/docs

## 🐛 Troubleshooting:

**"ModuleNotFoundError"**
- Make sure you activated the virtual environment: `venv\Scripts\activate`
- Run `pip install -r requirements.txt` again

**"Port 8000 already in use"**
- Use a different port: `uvicorn app.main:app --port 8001`

**"Can't find alembic"**
- Make sure you're in the backend folder
- Virtual environment must be activated

## 🎯 What to Test:

1. Register multiple users
2. Login with different users
3. Update user preferences
4. Try all the endpoints in Swagger UI
5. Check the database file: `backend/newsapp.db`

The backend API is fully functional and ready to use!
