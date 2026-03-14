from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, and_, desc
from app.models.article import Article
from app.models.user_interaction import UserInteraction
from app.models.article_category import ArticleCategory
from datetime import datetime, timedelta
from typing import List, Optional, Tuple, Dict
import logging

logger = logging.getLogger(__name__)


class RankingService:
    """Service for ranking and scoring articles"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def calculate_recency_score(self, published_at: datetime) -> float:
        """
        Calculate recency score based on article age
        
        Args:
            published_at: Article publication date
            
        Returns:
            Recency score (0.0 to 1.0)
        """
        now = datetime.utcnow()
        age = now - published_at
        
        # Linear decay over 7 days
        max_age_days = 7.0
        age_days = age.total_seconds() / 86400  # Convert to days
        
        if age_days >= max_age_days:
            return 0.0
        
        # 1.0 for now, decays to 0.0 over 7 days
        score = 1.0 - (age_days / max_age_days)
        return max(0.0, min(1.0, score))
    
    def get_interaction_counts(
        self,
        article_ids: List[str],
        time_window: timedelta
    ) -> Dict[str, Dict[str, int]]:
        """
        Get interaction counts for articles
        
        Args:
            article_ids: List of article UUIDs
            time_window: Time window for counting interactions
            
        Returns:
            Dictionary mapping article_id to interaction counts
        """
        cutoff_time = datetime.utcnow() - time_window
        
        # Query interactions
        interactions = self.db.query(
            UserInteraction.article_id,
            UserInteraction.interaction_type,
            func.count(UserInteraction.id).label('count')
        ).filter(
            UserInteraction.article_id.in_(article_ids),
            UserInteraction.created_at >= cutoff_time
        ).group_by(
            UserInteraction.article_id,
            UserInteraction.interaction_type
        ).all()
        
        # Build counts dictionary
        counts = {}
        for article_id, interaction_type, count in interactions:
            if article_id not in counts:
                counts[article_id] = {"views": 0, "likes": 0, "saves": 0}
            
            if interaction_type == "click":
                counts[article_id]["views"] = count
            elif interaction_type == "like":
                counts[article_id]["likes"] = count
            elif interaction_type == "save":
                counts[article_id]["saves"] = count
        
        return counts
    
    def calculate_top_score(
        self,
        article: Article,
        interaction_counts: Dict[str, Dict[str, int]],
        recency_weight: float = 0.05
    ) -> float:
        """
        Calculate top news score for an article
        
        Args:
            article: Article object
            interaction_counts: Dictionary of interaction counts
            recency_weight: Weight for recency component
            
        Returns:
            Composite score
        """
        # Get counts for this article
        counts = interaction_counts.get(str(article.id), {"views": 0, "likes": 0, "saves": 0})
        
        # Calculate recency score
        recency_score = self.calculate_recency_score(article.published_at)
        
        # Top news score: opens (clicks) are the primary signal
        # opens * 0.5 + likes * 0.3 + saves * 0.15 + recency * 0.05
        score = (
            counts["views"] * 0.5 +
            counts["likes"] * 0.3 +
            counts["saves"] * 0.15 +
            recency_score * 100 * recency_weight
        )
        
        return score
    
    def get_top_news(
        self,
        time_filter: str,
        category_id: Optional[int] = None,
        limit: int = 50
    ) -> List[Tuple[Article, float]]:
        """
        Get top news articles with scores
        
        Args:
            time_filter: 'today', 'week', or 'month'
            category_id: Optional category filter
            limit: Number of articles to return
            
        Returns:
            List of (Article, score) tuples
        """
        # Determine time window
        if time_filter == "today":
            time_window = timedelta(days=1)
        elif time_filter == "week":
            time_window = timedelta(days=7)
        elif time_filter == "month":
            time_window = timedelta(days=30)
        else:
            time_window = timedelta(days=1)
        
        cutoff_time = datetime.utcnow() - time_window
        
        # Build query with eager loading for categories
        query = self.db.query(Article).filter(
            Article.is_active == True,
            Article.published_at >= cutoff_time
        ).options(joinedload(Article.categories))
        
        # Filter by category if specified
        if category_id:
            query = query.join(ArticleCategory).filter(
                ArticleCategory.category_id == category_id
            )
        
        # Get articles
        articles = query.all()
        
        if not articles:
            return []
        
        # Get article IDs
        article_ids = [str(article.id) for article in articles]
        
        # Get interaction counts
        interaction_counts = self.get_interaction_counts(article_ids, time_window)
        
        # Calculate scores
        scored_articles = []
        for article in articles:
            score = self.calculate_top_score(article, interaction_counts)
            scored_articles.append((article, score))
        
        # Sort by score descending
        scored_articles.sort(key=lambda x: x[1], reverse=True)
        
        # Return top articles
        return scored_articles[:limit]
    
    def get_trending_categories(self, limit: int = 5) -> List[int]:
        """
        Get trending categories based on recent interactions
        
        Args:
            limit: Number of categories to return
            
        Returns:
            List of category IDs
        """
        cutoff_time = datetime.utcnow() - timedelta(hours=24)
        
        # Query interactions grouped by category
        trending = self.db.query(
            ArticleCategory.category_id,
            func.count(UserInteraction.id).label('interaction_count')
        ).join(
            UserInteraction,
            ArticleCategory.article_id == UserInteraction.article_id
        ).filter(
            UserInteraction.created_at >= cutoff_time
        ).group_by(
            ArticleCategory.category_id
        ).order_by(
            desc('interaction_count')
        ).limit(limit).all()
        
        return [category_id for category_id, count in trending]
