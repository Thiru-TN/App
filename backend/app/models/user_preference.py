from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class UserPreference(Base):
    """User preferences for personalization"""
    __tablename__ = "user_preferences"
    
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), primary_key=True)
    region_id = Column(Integer, ForeignKey('regions.id'), nullable=True)
    language_id = Column(Integer, ForeignKey('languages.id'), nullable=True)
    theme_mode = Column(String(10), default='light', nullable=False)
    accent_color = Column(String(20), default='blue', nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="preferences")
    region = relationship("Region")
    language = relationship("Language")
    
    def __repr__(self):
        return f"<UserPreference(user_id={self.user_id}, theme='{self.theme_mode}', accent='{self.accent_color}')>"
