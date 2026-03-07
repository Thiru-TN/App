from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import Optional, List


class ArticleBase(BaseModel):
    """Base article schema"""
    title: str
    summary: Optional[str] = None
    url: str
    source_name: Optional[str] = None
    category: Optional[str] = None
    published_at: datetime


class ArticleResponse(ArticleBase):
    """Article response with ID and category icon"""
    id: UUID
    category_icon: Optional[str] = None
    
    class Config:
        from_attributes = True


class ArticleListResponse(BaseModel):
    """Home feed response with multiple sections"""
    recommended: List[ArticleResponse]
    regional: List[ArticleResponse]
    latest: List[ArticleResponse]


class TopNewsResponse(BaseModel):
    """Top news article with ranking score"""
    id: UUID
    title: str
    summary: Optional[str]
    url: str
    source_name: str
    category: str
    score: float
    published_at: datetime
    
    class Config:
        from_attributes = True


class SearchResponse(BaseModel):
    """Search results with pagination"""
    results: List[ArticleResponse]
    total: int
    page: int
    limit: int
