from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.core.database import Base


class Language(Base):
    """Language model for content localization"""
    __tablename__ = "languages"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    code = Column(String(10), unique=True, nullable=False, index=True)
    
    # Relationships (to be added later)
    # articles = relationship("Article", back_populates="language")
    # user_preferences = relationship("UserPreference", back_populates="language")
    
    def __repr__(self):
        return f"<Language(id={self.id}, name='{self.name}', code='{self.code}')>"
