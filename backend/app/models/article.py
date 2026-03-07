from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class Article(BaseModel):
    """Article model for news content"""
    __tablename__ = "articles"
    
    title = Column(Text, nullable=False)
    summary = Column(Text, nullable=True)
    url = Column(Text, unique=True, nullable=False, index=True)
    source_name = Column(String(255), nullable=True)
    region_id = Column(Integer, ForeignKey('regions.id'), nullable=True)
    language_id = Column(Integer, ForeignKey('languages.id'), nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=True, index=True)
    
    # Relationships
    region = relationship("Region")
    language = relationship("Language")
    categories = relationship(
        "Category",
        secondary="article_categories",
        backref="articles"
    )
    embedding = relationship(
        "ArticleEmbedding",
        back_populates="article",
        uselist=False,
        cascade="all, delete-orphan"
    )
    interactions = relationship(
        "UserInteraction",
        back_populates="article",
        cascade="all, delete-orphan"
    )
    
    # Composite index for filtering by region and language
    __table_args__ = (
        Index('idx_article_region_language', 'region_id', 'language_id'),
    )
    
    def __repr__(self):
        return f"<Article(id={self.id}, title='{self.title[:50]}...', source='{self.source_name}')>"
