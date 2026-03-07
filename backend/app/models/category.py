from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.core.database import Base


class Category(Base):
    """Category model for article classification"""
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    icon_name = Column(String(100), nullable=False)
    
    # Relationships
    # article_categories = relationship("ArticleCategory", back_populates="category")
    # user_category_preferences = relationship("UserCategoryPreference", back_populates="category")
    
    def __repr__(self):
        return f"<Category(id={self.id}, name='{self.name}', icon='{self.icon_name}')>"
