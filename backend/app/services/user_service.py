from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.user import User
from app.models.user_preference import UserPreference
from app.models.user_category_preference import UserCategoryPreference
from app.models.user_interaction import UserInteraction
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class UserService:
    """Service for managing user profiles and preferences"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_user_preferences(self, user_id: str) -> Optional[UserPreference]:
        """
        Get user preferences
        
        Args:
            user_id: User UUID
            
        Returns:
            UserPreference object or None
        """
        return self.db.query(UserPreference).filter(
            UserPreference.user_id == user_id
        ).first()
    
    def get_category_weights(self, user_id: str) -> Dict[int, float]:
        """
        Get user's category weights
        
        Args:
            user_id: User UUID
            
        Returns:
            Dictionary mapping category_id to weight
        """
        preferences = self.db.query(UserCategoryPreference).filter(
            UserCategoryPreference.user_id == user_id
        ).all()
        
        return {pref.category_id: pref.weight for pref in preferences}
    
    def update_user_preferences(
        self,
        user_id: str,
        region_id: Optional[int] = None,
        language_id: Optional[int] = None,
        theme_mode: Optional[str] = None,
        accent_color: Optional[str] = None,
        category_weights: Optional[Dict[int, float]] = None
    ) -> UserPreference:
        """
        Update user preferences
        
        Args:
            user_id: User UUID
            region_id: Region ID
            language_id: Language ID
            theme_mode: Theme mode ('light' or 'dark')
            accent_color: Accent color
            category_weights: Dictionary of category weights
            
        Returns:
            Updated UserPreference object
        """
        try:
            # Get or create preferences
            preferences = self.get_user_preferences(user_id)
            
            if not preferences:
                preferences = UserPreference(user_id=user_id)
                self.db.add(preferences)
            
            # Update fields if provided
            if region_id is not None:
                preferences.region_id = region_id
            if language_id is not None:
                preferences.language_id = language_id
            if theme_mode is not None:
                preferences.theme_mode = theme_mode
            if accent_color is not None:
                preferences.accent_color = accent_color
            
            # Update category weights if provided
            if category_weights:
                for category_id, weight in category_weights.items():
                    # Validate weight range
                    weight = max(0.1, min(3.0, weight))
                    
                    cat_pref = self.db.query(UserCategoryPreference).filter(
                        UserCategoryPreference.user_id == user_id,
                        UserCategoryPreference.category_id == category_id
                    ).first()
                    
                    if cat_pref:
                        cat_pref.weight = weight
                    else:
                        cat_pref = UserCategoryPreference(
                            user_id=user_id,
                            category_id=category_id,
                            weight=weight
                        )
                        self.db.add(cat_pref)
            
            self.db.commit()
            self.db.refresh(preferences)
            
            logger.info(f"Updated preferences for user {user_id}")
            return preferences
        
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating preferences: {str(e)}")
            raise
    
    def get_user_stats(self, user_id: str) -> Dict[str, int]:
        """
        Get user statistics
        
        Args:
            user_id: User UUID
            
        Returns:
            Dictionary with interaction counts
        """
        # Count interactions by type
        stats = {}
        
        for interaction_type in ['like', 'save', 'click', 'not_interested']:
            count = self.db.query(func.count(UserInteraction.id)).filter(
                UserInteraction.user_id == user_id,
                UserInteraction.interaction_type == interaction_type
            ).scalar()
            
            stats[f"{interaction_type}s_count"] = count or 0
        
        return stats
    
    def soft_delete_user(self, user_id: str):
        """
        Soft delete user account
        
        Args:
            user_id: User UUID
        """
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            
            if user:
                user.is_active = False
                self.db.commit()
                logger.info(f"Soft deleted user {user_id}")
        
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting user: {str(e)}")
            raise
