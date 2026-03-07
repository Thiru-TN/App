from sqlalchemy import Column, String, DateTime, ForeignKey, ARRAY, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class UserEmbedding(Base):
    """User embeddings for personalized recommendations"""
    __tablename__ = "user_embeddings"
    
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), primary_key=True)
    embedding_vector = Column(ARRAY(Float), nullable=False)
    model_version = Column(String(50), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="embedding")
    
    def __repr__(self):
        return f"<UserEmbedding(user_id={self.user_id}, model='{self.model_version}')>"
