from sqlalchemy import Column, Integer, String, ForeignKey, Index, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class UserInteraction(BaseModel):
    """User interactions with articles for recommendation system"""
    __tablename__ = "user_interactions"
    
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False, index=True)
    article_id = Column(UUID(as_uuid=True), ForeignKey('articles.id'), nullable=False, index=True)
    interaction_type = Column(String(20), nullable=False, index=True)
    time_spent_seconds = Column(Integer, default=0, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="interactions")
    article = relationship("Article", back_populates="interactions")
    
    # Constraints and indexes
    __table_args__ = (
        Index('idx_user_article', 'user_id', 'article_id'),
        CheckConstraint(
            "interaction_type IN ('click', 'like', 'save', 'not_interested')",
            name='check_interaction_type'
        ),
    )
    
    def __repr__(self):
        return f"<UserInteraction(user_id={self.user_id}, article_id={self.article_id}, type='{self.interaction_type}')>"
