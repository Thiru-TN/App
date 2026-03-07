from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.core.database import Base


class Region(Base):
    """Region model for geographical categorization"""
    __tablename__ = "regions"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    code = Column(String(10), unique=True, nullable=False, index=True)
    
    # Relationships (to be added later)
    # articles = relationship("Article", back_populates="region")
    # user_preferences = relationship("UserPreference", back_populates="region")
    
    def __repr__(self):
        return f"<Region(id={self.id}, name='{self.name}', code='{self.code}')>"
