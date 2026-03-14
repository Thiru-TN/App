from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
import re


class UserCreate(BaseModel):
    """Schema for user registration"""
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=72)
    region_id: int = Field(..., gt=0)
    language_id: int = Field(..., gt=0)
    category_ids: List[int] = Field(..., min_length=1, max_length=10)
    
    @field_validator('username')
    @classmethod
    def validate_username(cls, v: str) -> str:
        """Validate username contains only alphanumeric characters and underscores"""
        if not re.match(r'^[a-zA-Z0-9_]+$', v):
            raise ValueError('Username must contain only alphanumeric characters and underscores')
        return v
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password strength"""
        if len(v) < 6:
            raise ValueError('Password must be at least 6 characters long')
        if len(v) > 72:
            raise ValueError('Password must be at most 72 characters long')
        return v
    
    @field_validator('category_ids')
    @classmethod
    def validate_category_ids(cls, v: List[int]) -> List[int]:
        """Validate category IDs are positive"""
        if not all(cat_id > 0 for cat_id in v):
            raise ValueError('All category IDs must be positive integers')
        if len(v) != len(set(v)):
            raise ValueError('Category IDs must be unique')
        return v


class UserLogin(BaseModel):
    """Schema for user login"""
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=1)


class Token(BaseModel):
    """Schema for JWT token response"""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schema for decoded token data"""
    username: Optional[str] = None
    user_id: Optional[str] = None
