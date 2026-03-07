from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional, List, Dict


class UserPreferencesUpdate(BaseModel):
    """Schema for updating user preferences"""
    region_id: Optional[int] = None
    language_id: Optional[int] = None
    theme_mode: Optional[str] = Field(None, regex="^(light|dark)$")
    accent_color: Optional[str] = None
    category_weights: Optional[Dict[int, float]] = None


class UserPreferencesResponse(BaseModel):
    """Schema for user preferences response"""
    user_id: UUID
    region_id: Optional[int]
    language_id: Optional[int]
    theme_mode: str
    accent_color: str
    category_weights: Dict[int, float]
    
    class Config:
        from_attributes = True


class UserProfileResponse(BaseModel):
    """Schema for user profile with stats"""
    id: UUID
    username: str
    created_at: str
    preferences: UserPreferencesResponse
    stats: Dict[str, int]  # likes_count, saves_count, etc.
    
    class Config:
        from_attributes = True
