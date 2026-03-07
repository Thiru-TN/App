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
        updated = service.update_user_preferences(
            user_id=str(current_user.id),
            region_id=preferences.region_id,
            language_id=preferences.language_id,
            theme_mode=preferences.theme_mode,
            accent_color=preferences.accent_color,
            category_weights=preferences.category_weights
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
