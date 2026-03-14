from sqlalchemy.orm import Session
from app.models.user_interaction import UserInteraction
from app.models.excluded_article import ExcludedArticle
from app.services.category_weight_service import CategoryWeightService
from app.tasks.embedding_tasks import update_user_embedding
from datetime import datetime, timedelta
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


class InteractionService:
    """Service for managing user interactions with articles"""
    
    def __init__(self, db: Session):
        self.db = db
        self.category_weight_service = CategoryWeightService(db)
    
    def record_interaction(
        self,
        user_id: str,
        article_id: str,
        interaction_type: str,
        time_spent: int = 0
    ) -> UserInteraction:
        """
        Record a user interaction with an article
        
        Args:
            user_id: User UUID
            article_id: Article UUID
            interaction_type: Type of interaction
            time_spent: Time spent on article in seconds
            
        Returns:
            Created interaction object
        """
        try:
            # Check if interaction already exists
            existing = self.db.query(UserInteraction).filter(
                UserInteraction.user_id == user_id,
                UserInteraction.article_id == article_id,
                UserInteraction.interaction_type == interaction_type
            ).first()
            
            if existing:
                # Update time spent if it's a click
                if interaction_type == 'click':
                    existing.time_spent_seconds += time_spent
                    self.db.commit()
                    return existing
                else:
                    # For other types, return existing
                    return existing
            
            # Create new interaction
            interaction = UserInteraction(
                user_id=user_id,
                article_id=article_id,
                interaction_type=interaction_type,
                time_spent_seconds=time_spent,
                is_active=True
            )
            self.db.add(interaction)
            self.db.flush()
            
            # Handle 'not_interested' - add to exclusions
            if interaction_type == 'not_interested':
                excluded_at = datetime.utcnow()
                expires_at = excluded_at + timedelta(days=30)
                
                exclusion = ExcludedArticle(
                    user_id=user_id,
                    article_id=article_id,
                    excluded_at=excluded_at,
                    expires_at=expires_at
                )
                self.db.add(exclusion)
                logger.info(f"Added article {article_id} to exclusions for user {user_id}")
            
            # Update category weights for like/not_interested
            if interaction_type in ['like', 'not_interested']:
                try:
                    self.category_weight_service.update_weight_for_interaction(
                        user_id=user_id,
                        article_id=article_id,
                        interaction_type=interaction_type
                    )
                    logger.info(f"Updated category weights for user {user_id}")
                except Exception as e:
                    logger.warning(f"Failed to update category weights: {e}")
                
                # Trigger user embedding update (async) - skip if Celery/Redis not available
                try:
                    update_user_embedding.delay(user_id)
                except Exception:
                    pass  # Redis/Celery not required for core functionality
            
            self.db.commit()
            self.db.refresh(interaction)
            
            logger.info(
                f"Recorded {interaction_type} interaction for user {user_id}, "
                f"article {article_id}"
            )
            return interaction
        
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error recording interaction: {str(e)}")
            raise
    
    def undo_interaction(
        self,
        user_id: str,
        article_id: str,
        interaction_type: str
    ):
        """
        Undo/delete an interaction
        
        Args:
            user_id: User UUID
            article_id: Article UUID
            interaction_type: Type of interaction to undo
        """
        try:
            # Find and delete interaction
            interaction = self.db.query(UserInteraction).filter(
                UserInteraction.user_id == user_id,
                UserInteraction.article_id == article_id,
                UserInteraction.interaction_type == interaction_type
            ).first()
            
            if not interaction:
                logger.warning(f"Interaction not found for undo: {user_id}, {article_id}")
                return
            
            self.db.delete(interaction)
            
            # Remove from exclusions if it was 'not_interested'
            if interaction_type == 'not_interested':
                exclusion = self.db.query(ExcludedArticle).filter(
                    ExcludedArticle.user_id == user_id,
                    ExcludedArticle.article_id == article_id
                ).first()
                
                if exclusion:
                    self.db.delete(exclusion)
                    logger.info(f"Removed article {article_id} from exclusions")
            
            # Trigger embedding update if it was a 'like'
            if interaction_type == 'like':
                try:
                    if hasattr(update_user_embedding, 'delay'):
                        update_user_embedding.delay(user_id)
                except Exception:
                    pass  # Redis/Celery not required for core functionality
            
            self.db.commit()
            logger.info(f"Undid {interaction_type} interaction for user {user_id}")
        
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error undoing interaction: {str(e)}")
            raise
    
    def get_user_interactions(
        self,
        user_id: str,
        interaction_type: Optional[str] = None
    ) -> List[UserInteraction]:
        """
        Get user's interactions
        
        Args:
            user_id: User UUID
            interaction_type: Optional filter by type
            
        Returns:
            List of interactions
        """
        query = self.db.query(UserInteraction).filter(
            UserInteraction.user_id == user_id
        )
        
        if interaction_type:
            query = query.filter(UserInteraction.interaction_type == interaction_type)
        
        return query.order_by(UserInteraction.created_at.desc()).all()
    
    def has_interaction(
        self,
        user_id: str,
        article_id: str,
        interaction_type: str
    ) -> bool:
        """
        Check if user has specific interaction with article
        
        Args:
            user_id: User UUID
            article_id: Article UUID
            interaction_type: Type of interaction
            
        Returns:
            True if interaction exists, False otherwise
        """
        exists = self.db.query(UserInteraction).filter(
            UserInteraction.user_id == user_id,
            UserInteraction.article_id == article_id,
            UserInteraction.interaction_type == interaction_type
        ).first()
        
        return exists is not None
