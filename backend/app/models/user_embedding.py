from sqlalchemy import Column, String, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
from app.models.base import GUID, JSONEncodedList


class UserEmbedding(Base):
    """User embeddings for personalized recommendations"""
    __tablename__ = "user_embeddings"
    
    user_id = Column(GUID(), ForeignKey('users.id'), primary_key=True)
    embedding_vector = Column(JSONEncodedList, nullable=False)
    model_version = Column(String(50), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="embedding")
    
    def __repr__(self):
        return f"<UserEmbedding(user_id={self.user_id}, model='{self.model_version}')>"
