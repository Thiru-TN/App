from sqlalchemy import Column, String, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
from app.models.base import GUID, JSONEncodedList


class ArticleEmbedding(Base):
    """Article embeddings for content-based recommendations"""
    __tablename__ = "article_embeddings"
    
    article_id = Column(GUID(), ForeignKey('articles.id'), primary_key=True)
    embedding_vector = Column(JSONEncodedList, nullable=False)
    model_version = Column(String(50), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    article = relationship("Article", back_populates="embedding")
    
    def __repr__(self):
        return f"<ArticleEmbedding(article_id={self.article_id}, model='{self.model_version}')>"
