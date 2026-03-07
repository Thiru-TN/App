from sqlalchemy import Column, String
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
from app.core.security import verify_password, get_password_hash


class User(BaseModel):
    """User model for authentication and personalization"""
    __tablename__ = "users"
    
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    
    # Relationships
    preferences = relationship(
        "UserPreference",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )
    category_preferences = relationship(
        "UserCategoryPreference",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    interactions = relationship(
        "UserInteraction",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    embedding = relationship(
        "UserEmbedding",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )
    
    def verify_password(self, plain_password: str) -> bool:
        """Verify password against stored hash"""
        return verify_password(plain_password, self.password_hash)
    
    def update_password(self, new_password: str) -> None:
        """Update user password with new hash"""
        self.password_hash = get_password_hash(new_password)
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}')>"
