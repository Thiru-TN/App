from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base


class ArticleCategory(Base):
    """Association table for many-to-many relationship between articles and categories"""
    __tablename__ = "article_categories"
    
    article_id = Column(UUID(as_uuid=True), ForeignKey('articles.id'), primary_key=True)
    category_id = Column(Integer, ForeignKey('categories.id'), primary_key=True)
    
    # Relationships
    article = relationship("Article")
    category = relationship("Category")
    
    def __repr__(self):
        return f"<ArticleCategory(article_id={self.article_id}, category_id={self.category_id})>"
