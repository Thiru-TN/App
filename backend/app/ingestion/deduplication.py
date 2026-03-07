from difflib import SequenceMatcher
from typing import List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
from app.models.article import Article


class DeduplicationService:
    """Service for detecting duplicate articles"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def find_similar_articles(
        self,
        title: str,
        published_at: datetime,
        threshold: float = 0.9
    ) -> List[Article]:
        """
        Find articles with similar titles within 24 hours
        
        Args:
            title: Article title to compare
            published_at: Publication date
            threshold: Similarity threshold (0.0 to 1.0)
            
        Returns:
            List of similar articles
        """
        # Get articles from last 24 hours
        time_window = published_at - timedelta(hours=24)
        recent_articles = self.db.query(Article).filter(
            Article.published_at >= time_window,
            Article.published_at <= published_at + timedelta(hours=1),
            Article.is_active == True
        ).all()
        
        similar_articles = []
        for article in recent_articles:
            similarity = self._calculate_similarity(title, article.title)
            if similarity >= threshold:
                similar_articles.append(article)
        
        return similar_articles
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity between two texts using SequenceMatcher
        
        Args:
            text1: First text
            text2: Second text
            
        Returns:
            Similarity ratio (0.0 to 1.0)
        """
        # Normalize texts
        text1_normalized = text1.lower().strip()
        text2_normalized = text2.lower().strip()
        
        # Calculate similarity
        matcher = SequenceMatcher(None, text1_normalized, text2_normalized)
        return matcher.ratio()
    
    def normalize_url(self, url: str) -> str:
        """
        Normalize URL by removing tracking parameters and fragments
        
        Args:
            url: Original URL
            
        Returns:
            Normalized URL
        """
        try:
            parsed = urlparse(url)
            
            # Parse query parameters
            query_params = parse_qs(parsed.query)
            
            # Remove tracking parameters
            tracking_params = {
                'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content',
                'fbclid', 'gclid', 'msclkid', 'ref', 'source'
            }
            
            cleaned_params = {
                k: v for k, v in query_params.items()
                if k.lower() not in tracking_params
            }
            
            # Rebuild query string
            new_query = urlencode(cleaned_params, doseq=True) if cleaned_params else ''
            
            # Rebuild URL without fragment
            normalized = urlunparse((
                parsed.scheme,
                parsed.netloc,
                parsed.path,
                parsed.params,
                new_query,
                ''  # Remove fragment
            ))
            
            return normalized
        except Exception:
            # If parsing fails, return original URL
            return url
    
    def check_duplicate_by_url(self, url: str) -> bool:
        """
        Check if article with normalized URL exists
        
        Args:
            url: Article URL
            
        Returns:
            True if duplicate found, False otherwise
        """
        normalized_url = self.normalize_url(url)
        
        # Check exact match
        exists = self.db.query(Article).filter(
            Article.url == normalized_url,
            Article.is_active == True
        ).first()
        
        return exists is not None
    
    def check_duplicate_by_title(
        self,
        title: str,
        published_at: datetime,
        threshold: float = 0.9
    ) -> bool:
        """
        Check if similar article exists by title
        
        Args:
            title: Article title
            published_at: Publication date
            threshold: Similarity threshold
            
        Returns:
            True if duplicate found, False otherwise
        """
        similar_articles = self.find_similar_articles(title, published_at, threshold)
        return len(similar_articles) > 0
