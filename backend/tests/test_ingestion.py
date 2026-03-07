import pytest
from app.ingestion.parser import RSSParser
from app.ingestion.storage import ArticleStorage
from app.ingestion.deduplication import DeduplicationService
from datetime import datetime


@pytest.fixture
def parser():
    """Create RSS parser instance"""
    return RSSParser()


@pytest.fixture
def storage(db):
    """Create article storage instance"""
    return ArticleStorage(db)


@pytest.fixture
def dedup_service(db):
    """Create deduplication service instance"""
    return DeduplicationService(db)


def test_parse_feed_entry(parser):
    """Test parsing a feed entry"""
    # Mock feed entry
    entry = {
        'title': 'Test Article Title',
        'summary': 'This is a test summary',
        'link': 'https://example.com/article',
        'published_parsed': None
    }
    
    feed_config = {
        'source_name': 'Test Source',
        'region_code': 'US',
        'language_code': 'en',
        'category_mapping': {'tech': 3}
    }
    
    result = parser.parse_entry(entry, feed_config)
    
    assert result is not None
    assert result['title'] == 'Test Article Title'
    assert result['url'] == 'https://example.com/article'
    assert result['source_name'] == 'Test Source'


def test_parse_entry_missing_title(parser):
    """Test parsing entry without title"""
    entry = {
        'summary': 'Summary without title',
        'link': 'https://example.com/article'
    }
    
    feed_config = {
        'source_name': 'Test Source',
        'region_code': 'US',
        'language_code': 'en',
        'category_mapping': {}
    }
    
    result = parser.parse_entry(entry, feed_config)
    
    assert result is None


def test_clean_html(parser):
    """Test HTML cleaning"""
    html_text = '<p>This is <strong>bold</strong> text</p>'
    cleaned = parser.clean_html(html_text)
    
    assert '<' not in cleaned
    assert '>' not in cleaned
    assert 'bold' in cleaned


def test_normalize_url(dedup_service):
    """Test URL normalization"""
    url_with_params = 'https://example.com/article?utm_source=test&utm_medium=email'
    normalized = dedup_service.normalize_url(url_with_params)
    
    assert 'utm_source' not in normalized
    assert 'utm_medium' not in normalized
    assert 'https://example.com/article' in normalized


def test_normalize_url_with_fragment(dedup_service):
    """Test URL normalization removes fragments"""
    url_with_fragment = 'https://example.com/article#section1'
    normalized = dedup_service.normalize_url(url_with_fragment)
    
    assert '#section1' not in normalized


def test_calculate_similarity(dedup_service):
    """Test text similarity calculation"""
    text1 = "This is a test article"
    text2 = "This is a test article"
    
    similarity = dedup_service._calculate_similarity(text1, text2)
    
    assert similarity == 1.0


def test_calculate_similarity_different(dedup_service):
    """Test similarity with different texts"""
    text1 = "This is a test article"
    text2 = "Completely different content"
    
    similarity = dedup_service._calculate_similarity(text1, text2)
    
    assert similarity < 0.5


def test_save_article(storage):
    """Test saving an article"""
    article_data = {
        'title': 'Test Article',
        'summary': 'Test summary',
        'url': 'https://example.com/test-article',
        'source_name': 'Test Source',
        'region_code': 'US',
        'language_code': 'en',
        'published_at': datetime.utcnow(),
        'category_ids': [1, 2]
    }
    
    article = storage.save_article(article_data)
    
    assert article is not None
    assert article.title == 'Test Article'
    assert article.url == 'https://example.com/test-article'


def test_save_duplicate_article(storage):
    """Test saving duplicate article"""
    article_data = {
        'title': 'Test Article',
        'summary': 'Test summary',
        'url': 'https://example.com/duplicate',
        'source_name': 'Test Source',
        'region_code': 'US',
        'language_code': 'en',
        'published_at': datetime.utcnow(),
        'category_ids': [1]
    }
    
    # Save first time
    article1 = storage.save_article(article_data)
    assert article1 is not None
    
    # Try to save again
    article2 = storage.save_article(article_data)
    assert article2 is None  # Should return None for duplicate


def test_article_exists(storage):
    """Test checking if article exists"""
    article_data = {
        'title': 'Existing Article',
        'summary': 'Test summary',
        'url': 'https://example.com/existing',
        'source_name': 'Test Source',
        'region_code': 'US',
        'language_code': 'en',
        'published_at': datetime.utcnow(),
        'category_ids': [1]
    }
    
    # Save article
    storage.save_article(article_data)
    
    # Check if exists
    exists = storage.article_exists('https://example.com/existing')
    assert exists is True


def test_article_not_exists(storage):
    """Test checking non-existent article"""
    exists = storage.article_exists('https://example.com/nonexistent')
    assert exists is False
