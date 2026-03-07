from sqlalchemy import Column, Integer, Float, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base


class UserCategoryPreference(Base):
    """User preferences for specific categories with weights"""
    __tablename__ = "user_category_preferences"
    
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), primary_key=True)
    category_id = Column(Integer, ForeignKey('categories.id'), primary_key=True)
    weight = Column(Float, default=1.0, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="category_preferences")
    category = relationship("Category")
    
    def __repr__(self):
        return f"<UserCategoryPreference(user_id={self.user_id}, category_id={self.category_id}, weight={self.weight})>"
