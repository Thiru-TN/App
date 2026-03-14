from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user, get_db
from app.schemas.user import (
    UserPreferencesUpdate,
    UserPreferencesResponse,
    UserProfileResponse
)
from app.models.user import User
from app.services.user_service import UserService

router = APIRouter()


@router.get("/preferences", response_model=UserPreferencesResponse)
async def get_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user preferences
    
    Returns:
        User preferences including theme, region, language, and category weights
    """
    try:
        service = UserService(db)
        preferences = service.get_user_preferences(str(current_user.id))
        
        if not preferences:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User preferences not found"
            )
        
        category_weights = service.get_category_weights(str(current_user.id))
        
        return UserPreferencesResponse(
            user_id=current_user.id,
            region_id=preferences.region_id,
            language_id=preferences.language_id,
            theme_mode=preferences.theme_mode,
            accent_color=preferences.accent_color,
            category_weights=category_weights
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get preferences: {str(e)}"
        )


@router.put("/preferences", response_model=UserPreferencesResponse)
async def update_preferences(
    preferences: UserPreferencesUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update user preferences
    
    Args:
        preferences: Updated preference values
        
    Returns:
        Updated user preferences
    """
    try:
        service = UserService(db)
        
        # Convert category_ids list to weights dict if provided
        category_weights = preferences.category_weights
        if preferences.category_ids is not None:
            # Set weight=1.0 for selected categories, remove others
            existing_weights = service.get_category_weights(str(current_user.id))
            category_weights = {str(cid): 1.0 for cid in preferences.category_ids}
        
        updated = service.update_user_preferences(
            user_id=str(current_user.id),
            region_id=preferences.region_id,
            language_id=preferences.language_id,
            theme_mode=preferences.theme_mode,
            accent_color=preferences.accent_color,
            category_weights=category_weights
        )
        
        category_weights = service.get_category_weights(str(current_user.id))
        
        return UserPreferencesResponse(
            user_id=current_user.id,
            region_id=updated.region_id,
            language_id=updated.language_id,
            theme_mode=updated.theme_mode,
            accent_color=updated.accent_color,
            category_weights=category_weights
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update preferences: {str(e)}"
        )


@router.get("/profile", response_model=UserProfileResponse)
async def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user profile with statistics
    
    Returns:
        User profile including preferences and interaction stats
    """
    try:
        service = UserService(db)
        
        # Get preferences
        preferences = service.get_user_preferences(str(current_user.id))
        if not preferences:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User preferences not found"
            )
        
        category_weights = service.get_category_weights(str(current_user.id))
        
        # Get stats
        stats = service.get_user_stats(str(current_user.id))
        
        return UserProfileResponse(
            id=current_user.id,
            username=current_user.username,
            created_at=current_user.created_at.isoformat(),
            preferences=UserPreferencesResponse(
                user_id=current_user.id,
                region_id=preferences.region_id,
                language_id=preferences.language_id,
                theme_mode=preferences.theme_mode,
                accent_color=preferences.accent_color,
                category_weights=category_weights
            ),
            stats=stats
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get profile: {str(e)}"
        )


@router.delete("/account")
async def delete_account(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Soft delete user account
    
    Returns:
        Success message
    """
    try:
        service = UserService(db)
        service.soft_delete_user(str(current_user.id))
        
        return {
            "message": "Account deleted successfully",
            "detail": "Your account has been deactivated"
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete account: {str(e)}"
        )


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """
    Logout user (client-side token invalidation)
    
    Note: JWT tokens are stateless, so logout is handled client-side
    by removing the token from storage.
    
    Returns:
        Success message
    """
    return {
        "message": "Logged out successfully",
        "detail": "Please remove the token from client storage"
    }


@router.get("/regions")
async def get_regions(db: Session = Depends(get_db)):
    """
    Get all available regions
    
    Returns:
        List of regions with id and name
    """
    try:
        from app.models.region import Region
        regions = db.query(Region).all()
        return {
            "regions": [
                {"id": region.id, "name": region.name}
                for region in regions
            ]
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get regions: {str(e)}"
        )


@router.get("/languages")
async def get_languages(db: Session = Depends(get_db)):
    """
    Get all available languages
    
    Returns:
        List of languages with id and name
    """
    try:
        from app.models.language import Language
        languages = db.query(Language).all()
        return {
            "languages": [
                {"id": language.id, "name": language.name}
                for language in languages
            ]
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get languages: {str(e)}"
        )


@router.get("/categories")
async def get_categories(db: Session = Depends(get_db)):
    """
    Get all available categories
    
    Returns:
        List of categories with id, name, and icon_name
    """
    try:
        from app.models.category import Category
        categories = db.query(Category).all()
        return {
            "categories": [
                {
                    "id": category.id,
                    "name": category.name,
                    "icon_name": category.icon_name or "article"
                }
                for category in categories
            ]
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get categories: {str(e)}"
        )


@router.get("/category-weights")
async def get_category_weights(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's category weights/preferences
    
    Returns:
        Dictionary of category_id: weight pairs
    """
    try:
        service = UserService(db)
        weights = service.get_category_weights(str(current_user.id))
        return {"weights": weights}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get category weights: {str(e)}"
        )


@router.get("/excluded-articles")
async def get_excluded_articles(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get list of articles user has hidden/excluded
    
    Returns:
        List of excluded articles
    """
    try:
        from app.models.excluded_article import ExcludedArticle
        from app.models.article import Article
        
        excluded = db.query(ExcludedArticle).filter(
            ExcludedArticle.user_id == current_user.id
        ).all()
        
        articles = []
        for exc in excluded:
            article = db.query(Article).filter(Article.id == exc.article_id).first()
            if article:
                articles.append({
                    "id": str(article.id),
                    "title": article.title,
                    "summary": article.summary,
                    "source_name": article.source_name,
                    "published_at": article.published_at.isoformat(),
                    "excluded_at": exc.created_at.isoformat()
                })
        
        return {"excluded_articles": articles}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get excluded articles: {str(e)}"
        )
