from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.article import Article
from app.models.article_category import ArticleCategory
from app.models.region import Region
from app.models.language import Language
from datetime import datetime, timedelta
from typing import Dict, Optional, List
from app.ingestion.deduplication import DeduplicationService


class ArticleStorage:
    """Service for storing articles in the database"""
    
    def __init__(self, db: Session):
        self.db = db
        self.dedup_service = DeduplicationService(db)
    
    def article_exists(self, url: str) -> bool:
        """
        Check if article with given URL exists
        
        Args:
            url: Article URL
            
        Returns:
            True if exists, False otherwise
        """
        normalized_url = self.dedup_service.normalize_url(url)
        exists = self.db.query(Article).filter(
            Article.url == normalized_url,
            Article.is_active == True
        ).first()
        return exists is not None
    
    def is_duplicate(self, title: str, published_at: datetime) -> bool:
        """
        Check for similar titles within 24 hours
        
        Args:
            title: Article title
            published_at: Publication date
            
        Returns:
            True if duplicate found, False otherwise
        """
        return self.dedup_service.check_duplicate_by_title(title, published_at)
    
    def save_article(self, article_data: Dict) -> Optional[Article]:
        """
        Save article to database with deduplication checks
        
        Args:
            article_data: Dictionary containing article information
            
        Returns:
            Article object if saved, None if duplicate or error
        """
        try:
            # Check if article already exists by URL
            if self.article_exists(article_data['url']):
                print(f"Article already exists: {article_data['url']}")
                return None
            
            # Check for duplicate by title
            if self.is_duplicate(article_data['title'], article_data['published_at']):
                print(f"Duplicate article found: {article_data['title']}")
                return None
            
            # Get region and language IDs
            region_id = self._get_region_id(article_data.get('region_code'))
            language_id = self._get_language_id(article_data.get('language_code'))
            
            # Create article
            article = Article(
                title=article_data['title'],
                summary=article_data.get('summary'),
                url=self.dedup_service.normalize_url(article_data['url']),
                source_name=article_data.get('source_name'),
                region_id=region_id,
                language_id=language_id,
                published_at=article_data.get('published_at'),
                is_active=True
            )
            
            self.db.add(article)
            self.db.flush()  # Flush to get article.id
            
            # Add categories
            category_ids = article_data.get('category_ids', [])
            if category_ids:
                self.save_article_with_categories(article, category_ids)
            
            # Commit transaction
            self.db.commit()
            self.db.refresh(article)
            
            print(f"Article saved: {article.title[:50]}...")
            return article
        
        except IntegrityError as e:
            self.db.rollback()
            print(f"Integrity error saving article: {str(e)}")
            return None
        except Exception as e:
            self.db.rollback()
            print(f"Error saving article: {str(e)}")
            return None
    
    def save_article_with_categories(self, article: Article, category_ids: List[int]):
        """
        Create ArticleCategory entries for article
        
        Args:
            article: Article object
            category_ids: List of category IDs
        """
        try:
            # Create ArticleCategory entries
            article_categories = [
                ArticleCategory(article_id=article.id, category_id=cat_id)
                for cat_id in category_ids
            ]
            
            # Bulk insert
            self.db.bulk_save_objects(article_categories)
        
        except Exception as e:
            print(f"Error saving article categories: {str(e)}")
            raise
    
    def mark_inactive(self, article_id: str):
        """
        Mark article as inactive (soft delete)
        
        Args:
            article_id: Article UUID
        """
        try:
            article = self.db.query(Article).filter(Article.id == article_id).first()
            if article:
                article.is_active = False
                self.db.commit()
                print(f"Article marked inactive: {article_id}")
        except Exception as e:
            self.db.rollback()
            print(f"Error marking article inactive: {str(e)}")
    
    def _get_region_id(self, region_code: str) -> Optional[int]:
        """
        Get region ID from region code
        
        Args:
            region_code: Region code (e.g., 'US', 'UK', 'IN')
            
        Returns:
            Region ID or None
        """
        if not region_code:
            return None
        
        region = self.db.query(Region).filter(Region.code == region_code).first()
        return region.id if region else None
    
    def _get_language_id(self, language_code: str) -> Optional[int]:
        """
        Get language ID from language code
        
        Args:
            language_code: Language code (e.g., 'en', 'es', 'fr')
            
        Returns:
            Language ID or None
        """
        if not language_code:
            return None
        
        language = self.db.query(Language).filter(Language.code == language_code).first()
        return language.id if language else None
