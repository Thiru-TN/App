from sqlalchemy import Column, String, DateTime, ForeignKey, ARRAY, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class ArticleEmbedding(Base):
    """Article embeddings for content-based recommendations"""
    __tablename__ = "article_embeddings"
    
    article_id = Column(UUID(as_uuid=True), ForeignKey('articles.id'), primary_key=True)
    embedding_vector = Column(ARRAY(Float), nullable=False)
    model_version = Column(String(50), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    article = relationship("Article", back_populates="embedding")
    
    def __repr__(self):
        return f"<ArticleEmbedding(article_id={self.article_id}, model='{self.model_version}')>"
