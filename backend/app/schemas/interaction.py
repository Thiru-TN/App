from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional


class InteractionCreate(BaseModel):
    """Schema for creating an interaction"""
    article_id: UUID
    interaction_type: str = Field(..., pattern="^(click|like|save|not_interested)$")
    time_spent_seconds: int = Field(default=0, ge=0)


class InteractionResponse(BaseModel):
    """Schema for interaction response"""
    id: UUID
    user_id: UUID
    article_id: UUID
    interaction_type: str
    time_spent_seconds: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class InteractionCheckResponse(BaseModel):
    """Schema for checking if interaction exists"""
    exists: bool
    interaction_id: Optional[UUID] = None
