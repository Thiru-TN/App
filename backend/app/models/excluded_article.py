from sqlalchemy import Column, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import timedelta
from app.core.database import Base


class ExcludedArticle(Base):
    """Articles excluded by users (not interested) with expiration"""
    __tablename__ = "excluded_articles"
    
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), primary_key=True)
    article_id = Column(UUID(as_uuid=True), ForeignKey('articles.id'), primary_key=True)
    excluded_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    
    # Relationships
    user = relationship("User")
    article = relationship("Article")
    
    # Index for cleanup jobs
    __table_args__ = (
        Index('idx_excluded_expires_at', 'expires_at'),
    )
    
    def __repr__(self):
        return f"<ExcludedArticle(user_id={self.user_id}, article_id={self.article_id})>"
