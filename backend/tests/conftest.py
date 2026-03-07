import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import Base, get_db
from app.main import app
from app.models.region import Region
from app.models.language import Language
from app.models.category import Category

# Test database URL
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Create test database and tables"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    
    # Seed basic data
    seed_test_data(db)
    
    yield db
    
    db.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """Create test client"""
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def seed_test_data(db):
    """Seed test database with basic data"""
    # Regions
    regions = [
        Region(id=1, name="United States", code="US"),
        Region(id=2, name="United Kingdom", code="UK"),
    ]
    for region in regions:
        db.add(region)
    
    # Languages
    languages = [
        Language(id=1, name="English", code="en"),
    ]
    for language in languages:
        db.add(language)
    
    # Categories
    categories = [
        Category(id=1, name="World", icon_name="public"),
        Category(id=2, name="Business", icon_name="business"),
        Category(id=3, name="Technology", icon_name="computer"),
    ]
    for category in categories:
        db.add(category)
    
    db.commit()


@pytest.fixture
def test_user_data():
    """Test user registration data"""
    return {
        "username": "testuser",
        "password": "password123",
        "region_id": 1,
        "language_id": 1,
        "category_ids": [1, 2, 3]
    }


@pytest.fixture
def auth_headers(client, test_user_data):
    """Get authentication headers for test user"""
    # Register user
    response = client.post("/api/v1/auth/register", json=test_user_data)
    token = response.json()["access_token"]
    
    return {"Authorization": f"Bearer {token}"}
