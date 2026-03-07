import pytest
from fastapi import status
from app.models.article import Article
from datetime import datetime


@pytest.fixture
def test_article(db):
    """Create a test article"""
    article = Article(
        title="Test Article",
        summary="Test summary",
        url="https://example.com/test",
        source_name="Test Source",
        region_id=1,
        language_id=1,
        published_at=datetime.utcnow(),
        is_active=True
    )
    db.add(article)
    db.commit()
    db.refresh(article)
    return article


def test_like_article(client, auth_headers, test_article):
    """Test liking an article"""
    interaction_data = {
        "article_id": str(test_article.id),
        "interaction_type": "like",
        "time_spent_seconds": 0
    }
    
    response = client.post(
        "/api/v1/interactions",
        json=interaction_data,
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["interaction_type"] == "like"
    assert data["article_id"] == str(test_article.id)


def test_save_article(client, auth_headers, test_article):
    """Test saving an article"""
    interaction_data = {
        "article_id": str(test_article.id),
        "interaction_type": "save",
        "time_spent_seconds": 0
    }
    
    response = client.post(
        "/api/v1/interactions",
        json=interaction_data,
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["interaction_type"] == "save"


def test_not_interested(client, auth_headers, test_article):
    """Test marking article as not interested"""
    interaction_data = {
        "article_id": str(test_article.id),
        "interaction_type": "not_interested",
        "time_spent_seconds": 0
    }
    
    response = client.post(
        "/api/v1/interactions",
        json=interaction_data,
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["interaction_type"] == "not_interested"


def test_click_article(client, auth_headers, test_article):
    """Test recording article click"""
    interaction_data = {
        "article_id": str(test_article.id),
        "interaction_type": "click",
        "time_spent_seconds": 30
    }
    
    response = client.post(
        "/api/v1/interactions",
        json=interaction_data,
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["interaction_type"] == "click"
    assert data["time_spent_seconds"] == 30


def test_undo_interaction(client, auth_headers, test_article):
    """Test undoing an interaction"""
    # First, create an interaction
    interaction_data = {
        "article_id": str(test_article.id),
        "interaction_type": "like",
        "time_spent_seconds": 0
    }
    client.post(
        "/api/v1/interactions",
        json=interaction_data,
        headers=auth_headers
    )
    
    # Then undo it
    response = client.delete(
        f"/api/v1/interactions/{test_article.id}/like",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK


def test_check_interaction_exists(client, auth_headers, test_article):
    """Test checking if interaction exists"""
    # Create interaction
    interaction_data = {
        "article_id": str(test_article.id),
        "interaction_type": "like",
        "time_spent_seconds": 0
    }
    client.post(
        "/api/v1/interactions",
        json=interaction_data,
        headers=auth_headers
    )
    
    # Check if it exists
    response = client.get(
        f"/api/v1/interactions/check/{test_article.id}?interaction_type=like",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["exists"] is True


def test_check_interaction_not_exists(client, auth_headers, test_article):
    """Test checking non-existent interaction"""
    response = client.get(
        f"/api/v1/interactions/check/{test_article.id}?interaction_type=like",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["exists"] is False


def test_interaction_without_auth(client, test_article):
    """Test creating interaction without authentication"""
    interaction_data = {
        "article_id": str(test_article.id),
        "interaction_type": "like",
        "time_spent_seconds": 0
    }
    
    response = client.post("/api/v1/interactions", json=interaction_data)
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_invalid_interaction_type(client, auth_headers, test_article):
    """Test creating interaction with invalid type"""
    interaction_data = {
        "article_id": str(test_article.id),
        "interaction_type": "invalid_type",
        "time_spent_seconds": 0
    }
    
    response = client.post(
        "/api/v1/interactions",
        json=interaction_data,
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
