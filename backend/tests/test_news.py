import pytest
from fastapi import status
from app.models.article import Article
from datetime import datetime, timedelta


@pytest.fixture
def sample_articles(db):
    """Create sample articles for testing"""
    articles = []
    for i in range(5):
        article = Article(
            title=f"Test Article {i}",
            summary=f"Summary for article {i}",
            url=f"https://example.com/article-{i}",
            source_name="Test Source",
            region_id=1,
            language_id=1,
            published_at=datetime.utcnow() - timedelta(hours=i),
            is_active=True
        )
        db.add(article)
        articles.append(article)
    
    db.commit()
    return articles


def test_home_feed(client, auth_headers, sample_articles):
    """Test home feed endpoint"""
    response = client.get("/api/v1/news/home", headers=auth_headers)
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "recommended" in data
    assert "regional" in data
    assert "latest" in data
    assert isinstance(data["recommended"], list)
    assert isinstance(data["regional"], list)
    assert isinstance(data["latest"], list)


def test_home_feed_unauthorized(client):
    """Test home feed without authentication"""
    response = client.get("/api/v1/news/home")
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_top_news_today(client, sample_articles):
    """Test top news with today filter"""
    response = client.get("/api/v1/news/top?time_filter=today")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)


def test_top_news_week(client, sample_articles):
    """Test top news with week filter"""
    response = client.get("/api/v1/news/top?time_filter=week")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)


def test_top_news_with_category(client, sample_articles):
    """Test top news with category filter"""
    response = client.get("/api/v1/news/top?time_filter=today&category_id=1")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)


def test_top_news_invalid_filter(client):
    """Test top news with invalid time filter"""
    response = client.get("/api/v1/news/top?time_filter=invalid")
    
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_search_articles(client, sample_articles):
    """Test article search"""
    response = client.get("/api/v1/news/search?q=Test")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "results" in data
    assert "total" in data
    assert "page" in data
    assert "limit" in data
    assert isinstance(data["results"], list)


def test_search_with_category(client, sample_articles):
    """Test article search with category filter"""
    response = client.get("/api/v1/news/search?q=Test&category_id=1")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "results" in data


def test_search_empty_query(client):
    """Test search with empty query"""
    response = client.get("/api/v1/news/search?q=")
    
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_search_pagination(client, sample_articles):
    """Test search with pagination"""
    response = client.get("/api/v1/news/search?q=Test&page=1&limit=2")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["page"] == 1
    assert data["limit"] == 2


def test_saved_articles(client, auth_headers):
    """Test getting saved articles"""
    response = client.get("/api/v1/news/saved", headers=auth_headers)
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)


def test_liked_articles(client, auth_headers):
    """Test getting liked articles"""
    response = client.get("/api/v1/news/liked", headers=auth_headers)
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)
