from sqlalchemy.orm import Session
from app.models.user_category_preference import UserCategoryPreference
from app.models.article import Article
from app.models.article_category import ArticleCategory
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class CategoryWeightService:
    """Service for managing user category preference weights"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_category_weights(self, user_id: str) -> Dict[int, float]:
        """
        Get all category weights for a user
        
        Args:
            user_id: User UUID
            
        Returns:
            Dictionary mapping category_id to weight
        """
        preferences = self.db.query(UserCategoryPreference).filter(
            UserCategoryPreference.user_id == user_id
        ).all()
        
        return {pref.category_id: pref.weight for pref in preferences}
    
    def update_weight_for_interaction(
        self,
        user_id: str,
        article_id: str,
        interaction_type: str
    ):
        """
        Update category weights based on user interaction
        
        Args:
            user_id: User UUID
            article_id: Article UUID
            interaction_type: Type of interaction ('like', 'not_interested', etc.)
        """
        try:
            # Get article categories
            article_categories = self.db.query(ArticleCategory).filter(
                ArticleCategory.article_id == article_id
            ).all()
            
            if not article_categories:
                logger.warning(f"No categories found for article {article_id}")
                return
            
            # Update weight for each category
            for article_cat in article_categories:
                category_id = article_cat.category_id
                
                # Get current weight
                pref = self.db.query(UserCategoryPreference).filter(
                    UserCategoryPreference.user_id == user_id,
                    UserCategoryPreference.category_id == category_id
                ).first()
                
                if not pref:
                    # Create preference if doesn't exist
                    pref = UserCategoryPreference(
                        user_id=user_id,
                        category_id=category_id,
                        weight=1.0
                    )
                    self.db.add(pref)
                
                current_weight = pref.weight
                
                # Calculate new weight based on interaction type
                if interaction_type == 'like':
                    new_weight = min(3.0, current_weight * 1.3)
                elif interaction_type == 'not_interested':
                    new_weight = max(0.1, current_weight * 0.7)
                else:
                    # For other interactions (click, save), slight increase
                    new_weight = min(3.0, current_weight * 1.1)
                
                pref.weight = new_weight
                logger.info(
                    f"Updated weight for user {user_id}, category {category_id}: "
                    f"{current_weight:.2f} -> {new_weight:.2f}"
                )
            
            self.db.commit()
        
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating category weights: {str(e)}")
            raise
    
    def reset_weights_to_default(self, user_id: str):
        """
        Reset all category weights to default (1.0)
        
        Args:
            user_id: User UUID
        """
        try:
            preferences = self.db.query(UserCategoryPreference).filter(
                UserCategoryPreference.user_id == user_id
            ).all()
            
            for pref in preferences:
                pref.weight = 1.0
            
            self.db.commit()
            logger.info(f"Reset all category weights for user {user_id}")
        
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error resetting category weights: {str(e)}")
            raise
    
    def get_top_categories(self, user_id: str, limit: int = 5) -> List[int]:
        """
        Get top categories by weight for a user
        
        Args:
            user_id: User UUID
            limit: Number of top categories to return
            
        Returns:
            List of category IDs sorted by weight descending
        """
        preferences = self.db.query(UserCategoryPreference).filter(
            UserCategoryPreference.user_id == user_id
        ).order_by(UserCategoryPreference.weight.desc()).limit(limit).all()
        
        return [pref.category_id for pref in preferences]
