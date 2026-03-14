from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc, and_, or_
from app.models.article import Article
from app.models.user import User
from app.models.user_embedding import UserEmbedding
from app.models.article_embedding import ArticleEmbedding
from app.models.excluded_article import ExcludedArticle
from app.models.user_interaction import UserInteraction
from app.models.user_preference import UserPreference
from app.ml.similarity import batch_cosine_similarity
from typing import List, Tuple, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class RecommendationService:
    """Service for generating personalized article recommendations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_user_embedding_vector(self, user_id: str) -> Optional[List[float]]:
        """
        Get user's embedding vector
        
        Args:
            user_id: User UUID
            
        Returns:
            Embedding vector or None if not found
        """
        user_embedding = self.db.query(UserEmbedding).filter(
            UserEmbedding.user_id == user_id
        ).first()
        
        if not user_embedding:
            logger.warning(f"No embedding found for user {user_id}")
            return None
        
        return user_embedding.embedding_vector
    
    def get_candidate_articles(
        self,
        user_id: str,
        limit: int = 500
    ) -> List[Article]:
        """
        Get candidate articles for recommendation
        
        Args:
            user_id: User UUID
            limit: Maximum number of candidates
            
        Returns:
            List of candidate articles
        """
        # Get user preferences
        user_pref = self.db.query(UserPreference).filter(
            UserPreference.user_id == user_id
        ).first()
        
        # Get excluded article IDs
        excluded_ids = self.db.query(ExcludedArticle.article_id).filter(
            ExcludedArticle.user_id == user_id,
            ExcludedArticle.expires_at > datetime.utcnow()
        ).all()
        excluded_ids = [ex[0] for ex in excluded_ids]
        
        # Get articles user has already interacted with
        interacted_ids = self.db.query(UserInteraction.article_id).filter(
            UserInteraction.user_id == user_id
        ).all()
        interacted_ids = [inter[0] for inter in interacted_ids]
        
        # Combine exclusions
        all_excluded = set(excluded_ids + interacted_ids)
        
        # Build query
        query = self.db.query(Article).filter(
            Article.is_active == True,
            Article.published_at >= datetime.utcnow() - timedelta(days=7)
        )
        
        # Filter by user's region and language if available
        if user_pref:
            if user_pref.region_id:
                query = query.filter(Article.region_id == user_pref.region_id)
            if user_pref.language_id:
                query = query.filter(Article.language_id == user_pref.language_id)
        
        # Exclude already seen/excluded articles
        if all_excluded:
            query = query.filter(~Article.id.in_(all_excluded))
        
        # Order by published date and limit
        articles = query.options(joinedload(Article.categories)).order_by(desc(Article.published_at)).limit(limit).all()
        
        return articles
    
    def get_recommended_articles(
        self,
        user_id: str,
        limit: int = 20
    ) -> List[Article]:
        """
        Get personalized recommended articles
        
        Args:
            user_id: User UUID
            limit: Number of articles to return
            
        Returns:
            List of recommended articles
        """
        # Get user embedding
        user_vector = self.get_user_embedding_vector(user_id)
        
        # Cold start: return latest articles if no embedding
        if not user_vector:
            logger.info(f"Cold start for user {user_id}, returning latest articles")
            return self.get_latest_articles(limit)
        
        # Get candidate articles
        candidates = self.get_candidate_articles(user_id, limit=500)
        
        if not candidates:
            logger.warning(f"No candidate articles found for user {user_id}")
            return []
        
        # Get article IDs
        article_ids = [article.id for article in candidates]
        
        # Get article embeddings
        embeddings = self.db.query(ArticleEmbedding).filter(
            ArticleEmbedding.article_id.in_(article_ids)
        ).all()
        
        if not embeddings:
            logger.warning("No embeddings found for candidate articles")
            return candidates[:limit]
        
        # Create mapping of article_id to embedding
        embedding_map = {emb.article_id: emb.embedding_vector for emb in embeddings}
        
        # Filter candidates to only those with embeddings
        candidates_with_embeddings = [
            article for article in candidates
            if article.id in embedding_map
        ]
        
        if not candidates_with_embeddings:
            return candidates[:limit]
        
        # Compute similarities
        vectors = [embedding_map[article.id] for article in candidates_with_embeddings]
        similarities = batch_cosine_similarity(user_vector, vectors)
        
        # Combine articles with scores
        scored_articles = list(zip(candidates_with_embeddings, similarities))
        
        # Sort by similarity descending
        scored_articles.sort(key=lambda x: x[1], reverse=True)
        
        # Return top articles
        recommended = [article for article, score in scored_articles[:limit]]
        
        logger.info(f"Generated {len(recommended)} recommendations for user {user_id}")
        return recommended
    
    def get_regional_articles(
        self,
        user_id: str,
        limit: int = 10
    ) -> List[Article]:
        """
        Get articles from user's region
        
        Args:
            user_id: User UUID
            limit: Number of articles to return
            
        Returns:
            List of regional articles
        """
        # Get user preferences
        user_pref = self.db.query(UserPreference).filter(
            UserPreference.user_id == user_id
        ).first()
        
        query = self.db.query(Article).filter(
            Article.is_active == True,
            Article.published_at >= datetime.utcnow() - timedelta(days=3)
        ).options(joinedload(Article.categories))

        if user_pref and user_pref.region_id:
            query = query.filter(Article.region_id == user_pref.region_id)

        return query.order_by(desc(Article.published_at)).limit(limit).all()
    
    def get_latest_articles(self, limit: int = 10) -> List[Article]:
        """
        Get most recent articles (no personalization)
        
        Args:
            limit: Number of articles to return
            
        Returns:
            List of latest articles
        """
        articles = self.db.query(Article).filter(
            Article.is_active == True
        ).options(joinedload(Article.categories)).order_by(desc(Article.published_at)).limit(limit).all()
        
        return articles
    
    def get_home_feed(self, user_id: str) -> dict:
        """
        Get complete home feed with multiple sections
        
        Args:
            user_id: User UUID
            
        Returns:
            Dictionary with recommended, regional, and latest articles
        """
        recommended = self.get_recommended_articles(user_id, limit=20)
        regional = self.get_regional_articles(user_id, limit=10)
        latest = self.get_latest_articles(limit=10)
        
        return {
            "recommended": recommended,
            "regional": regional,
            "latest": latest
        }
