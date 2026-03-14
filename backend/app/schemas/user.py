from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional, List, Dict


class UserPreferencesUpdate(BaseModel):
    """Schema for updating user preferences"""
    region_id: Optional[int] = None
    language_id: Optional[int] = None
    theme_mode: Optional[str] = Field(None, pattern="^(light|dark|system)$")
    accent_color: Optional[str] = None
    category_weights: Optional[Dict[str, float]] = None
    category_ids: Optional[List[int]] = None  # Alternative: set categories by ID list


class UserPreferencesResponse(BaseModel):
    """Schema for user preferences response"""
    user_id: UUID
    region_id: Optional[int]
    language_id: Optional[int]
    theme_mode: str
    accent_color: str
    category_weights: Dict[str, float]
    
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
