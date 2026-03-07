from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_, desc
from app.core.dependencies import get_current_user, get_db
from app.services.recommendation_service import RecommendationService
from app.services.ranking_service import RankingService
from app.schemas.article import (
    ArticleListResponse,
    ArticleResponse,
    TopNewsResponse,
    SearchResponse
)
from app.models.user import User
from app.models.article import Article
from app.models.user_interaction import UserInteraction
from typing import Optional, List

router = APIRouter()


@router.get("/home", response_model=ArticleListResponse)
async def get_home_feed(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get personalized home feed with recommended, regional, and latest articles
    
    Returns:
        ArticleListResponse with three sections
    """
    try:
        service = RecommendationService(db)
        feed = service.get_home_feed(str(current_user.id))
        
        # Convert to response models
        def to_response(article: Article) -> ArticleResponse:
            return ArticleResponse(
                id=article.id,
                title=article.title,
                summary=article.summary,
                url=article.url,
                source_name=article.source_name,
                category=None,  # TODO: Get primary category
                published_at=article.published_at,
                category_icon=None
            )
        
        return ArticleListResponse(
            recommended=[to_response(a) for a in feed["recommended"]],
            regional=[to_response(a) for a in feed["regional"]],
            latest=[to_response(a) for a in feed["latest"]]
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get home feed: {str(e)}"
        )


@router.get("/top", response_model=List[TopNewsResponse])
async def get_top_news(
    time_filter: str = Query("today", regex="^(today|week|month)$"),
    category_id: Optional[int] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """
    Get top news articles ranked by engagement
    
    Args:
        time_filter: Time period ('today', 'week', 'month')
        category_id: Optional category filter
        page: Page number
        limit: Items per page
        
    Returns:
        List of top news articles with scores
    """
    try:
        service = RankingService(db)
        scored_articles = service.get_top_news(
            time_filter=time_filter,
            category_id=category_id,
            limit=limit * page  # Get enough for pagination
        )
        
        # Apply pagination
        start = (page - 1) * limit
        end = start + limit
        paginated = scored_articles[start:end]
        
        # Convert to response models
        results = []
        for article, score in paginated:
            results.append(TopNewsResponse(
                id=article.id,
                title=article.title,
                summary=article.summary,
                url=article.url,
                source_name=article.source_name or "Unknown",
                category="General",  # TODO: Get primary category
                score=score,
                published_at=article.published_at
            ))
        
        return results
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get top news: {str(e)}"
        )


@router.get("/saved", response_model=List[ArticleResponse])
async def get_saved_articles(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's saved articles
    
    Args:
        page: Page number
        limit: Items per page
        
    Returns:
        List of saved articles
    """
    try:
        # Get saved article IDs
        saved_interactions = db.query(UserInteraction).filter(
            UserInteraction.user_id == current_user.id,
            UserInteraction.interaction_type == 'save'
        ).order_by(desc(UserInteraction.created_at)).all()
        
        article_ids = [interaction.article_id for interaction in saved_interactions]
        
        if not article_ids:
            return []
        
        # Get articles
        articles = db.query(Article).filter(
            Article.id.in_(article_ids),
            Article.is_active == True
        ).all()
        
        # Apply pagination
        start = (page - 1) * limit
        end = start + limit
        paginated = articles[start:end]
        
        # Convert to response models
        results = [
            ArticleResponse(
                id=article.id,
                title=article.title,
                summary=article.summary,
                url=article.url,
                source_name=article.source_name,
                category=None,
                published_at=article.published_at,
                category_icon=None
            )
            for article in paginated
        ]
        
        return results
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get saved articles: {str(e)}"
        )


@router.get("/liked", response_model=List[ArticleResponse])
async def get_liked_articles(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's liked articles
    
    Args:
        page: Page number
        limit: Items per page
        
    Returns:
        List of liked articles
    """
    try:
        # Get liked article IDs
        liked_interactions = db.query(UserInteraction).filter(
            UserInteraction.user_id == current_user.id,
            UserInteraction.interaction_type == 'like'
        ).order_by(desc(UserInteraction.created_at)).all()
        
        article_ids = [interaction.article_id for interaction in liked_interactions]
        
        if not article_ids:
            return []
        
        # Get articles
        articles = db.query(Article).filter(
            Article.id.in_(article_ids),
            Article.is_active == True
        ).all()
        
        # Apply pagination
        start = (page - 1) * limit
        end = start + limit
        paginated = articles[start:end]
        
        # Convert to response models
        results = [
            ArticleResponse(
                id=article.id,
                title=article.title,
                summary=article.summary,
                url=article.url,
                source_name=article.source_name,
                category=None,
                published_at=article.published_at,
                category_icon=None
            )
            for article in paginated
        ]
        
        return results
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get liked articles: {str(e)}"
        )


@router.get("/search", response_model=SearchResponse)
async def search_articles(
    q: str = Query(..., min_length=2),
    category_id: Optional[int] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """
    Search articles by title and summary
    
    Args:
        q: Search query
        category_id: Optional category filter
        page: Page number
        limit: Items per page
        
    Returns:
        Search results with pagination info
    """
    try:
        # Build search query
        search_pattern = f"%{q}%"
        query = db.query(Article).filter(
            Article.is_active == True,
            or_(
                Article.title.ilike(search_pattern),
                Article.summary.ilike(search_pattern)
            )
        )
        
        # Filter by category if specified
        if category_id:
            from app.models.article_category import ArticleCategory
            query = query.join(ArticleCategory).filter(
                ArticleCategory.category_id == category_id
            )
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        articles = query.order_by(desc(Article.published_at)).offset(
            (page - 1) * limit
        ).limit(limit).all()
        
        # Convert to response models
        results = [
            ArticleResponse(
                id=article.id,
                title=article.title,
                summary=article.summary,
                url=article.url,
                source_name=article.source_name,
                category=None,
                published_at=article.published_at,
                category_icon=None
            )
            for article in articles
        ]
        
        return SearchResponse(
            results=results,
            total=total,
            page=page,
            limit=limit
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}"
        )
