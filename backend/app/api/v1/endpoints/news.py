from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session, joinedload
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
from app.models.article_category import ArticleCategory
from app.models.user_interaction import UserInteraction
from typing import Optional, List

router = APIRouter()


def article_to_response(article: Article) -> ArticleResponse:
    """Convert Article model to ArticleResponse, including primary category."""
    category_name = None
    category_icon = None
    if article.categories:
        cat = article.categories[0]
        category_name = cat.name
        category_icon = cat.icon_name
    return ArticleResponse(
        id=article.id,
        title=article.title,
        summary=article.summary,
        url=article.url,
        source_name=article.source_name,
        category=category_name,
        published_at=article.published_at,
        category_icon=category_icon
    )


@router.get("/home", response_model=ArticleListResponse)
async def get_home_feed(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        service = RecommendationService(db)
        feed = service.get_home_feed(str(current_user.id))
        return ArticleListResponse(
            recommended=[article_to_response(a) for a in feed["recommended"]],
            regional=[article_to_response(a) for a in feed["regional"]],
            latest=[article_to_response(a) for a in feed["latest"]]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get home feed: {str(e)}"
        )


@router.get("/top", response_model=List[TopNewsResponse])
async def get_top_news(
    time_filter: str = Query("today", pattern="^(today|week|month)$"),
    category_id: Optional[int] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """
    Get top news ranked by number of opens (clicks) + likes + saves.
    Filtered by day/week/month.
    """
    try:
        service = RankingService(db)
        scored_articles = service.get_top_news(
            time_filter=time_filter,
            category_id=category_id,
            limit=limit * page
        )
        start = (page - 1) * limit
        end = start + limit
        paginated = scored_articles[start:end]

        results = []
        for article, score in paginated:
            category_name = "General"
            if article.categories:
                category_name = article.categories[0].name
            results.append(TopNewsResponse(
                id=article.id,
                title=article.title,
                summary=article.summary,
                url=article.url,
                source_name=article.source_name or "Unknown",
                category=category_name,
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
    try:
        saved_interactions = db.query(UserInteraction).filter(
            UserInteraction.user_id == current_user.id,
            UserInteraction.interaction_type == 'save'
        ).order_by(desc(UserInteraction.created_at)).offset(
            (page - 1) * limit
        ).limit(limit).all()

        article_ids = [i.article_id for i in saved_interactions]
        if not article_ids:
            return []

        articles = db.query(Article).filter(
            Article.id.in_(article_ids),
            Article.is_active == True
        ).options(joinedload(Article.categories)).all()

        # Preserve saved order
        article_map = {str(a.id): a for a in articles}
        return [article_to_response(article_map[str(aid)]) for aid in article_ids if str(aid) in article_map]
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
    try:
        liked_interactions = db.query(UserInteraction).filter(
            UserInteraction.user_id == current_user.id,
            UserInteraction.interaction_type == 'like'
        ).order_by(desc(UserInteraction.created_at)).offset(
            (page - 1) * limit
        ).limit(limit).all()

        article_ids = [i.article_id for i in liked_interactions]
        if not article_ids:
            return []

        articles = db.query(Article).filter(
            Article.id.in_(article_ids),
            Article.is_active == True
        ).options(joinedload(Article.categories)).all()

        article_map = {str(a.id): a for a in articles}
        return [article_to_response(article_map[str(aid)]) for aid in article_ids if str(aid) in article_map]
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
    try:
        search_pattern = f"%{q}%"
        query = db.query(Article).filter(
            Article.is_active == True,
            or_(
                Article.title.ilike(search_pattern),
                Article.summary.ilike(search_pattern)
            )
        ).options(joinedload(Article.categories))

        if category_id:
            query = query.join(ArticleCategory).filter(
                ArticleCategory.category_id == category_id
            )

        total = query.count()
        articles = query.order_by(desc(Article.published_at)).offset(
            (page - 1) * limit
        ).limit(limit).all()

        return SearchResponse(
            results=[article_to_response(a) for a in articles],
            total=total,
            page=page,
            limit=limit
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}"
        )
