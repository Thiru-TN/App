from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta
from app.models.user import User
from app.models.user_preference import UserPreference
from app.models.user_category_preference import UserCategoryPreference
from app.models.user_embedding import UserEmbedding
from app.schemas.auth import UserCreate
from app.core.security import get_password_hash, verify_password, create_access_token
from fastapi import HTTPException, status


class AuthService:
    """Service for authentication and user management"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def register_user(self, user_data: UserCreate) -> User:
        """
        Register a new user with preferences and category selections
        
        Args:
            user_data: User registration data
            
        Returns:
            Created user object
            
        Raises:
            HTTPException: If username already exists or validation fails
        """
        # Check if username already exists
        existing_user = self.db.query(User).filter(User.username == user_data.username).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already registered"
            )
        
        # Hash password
        hashed_password = get_password_hash(user_data.password)
        
        # Create user
        user = User(
            username=user_data.username,
            password_hash=hashed_password,
            is_active=True
        )
        self.db.add(user)
        self.db.flush()  # Flush to get user.id
        
        # Create user preferences
        user_preference = UserPreference(
            user_id=user.id,
            region_id=user_data.region_id,
            language_id=user_data.language_id,
            theme_mode='light',
            accent_color='blue'
        )
        self.db.add(user_preference)
        
        # Create user category preferences
        for category_id in user_data.category_ids:
            category_pref = UserCategoryPreference(
                user_id=user.id,
                category_id=category_id,
                weight=1.0
            )
            self.db.add(category_pref)
        
        # Create empty user embedding (will be updated by ML service)
        user_embedding = UserEmbedding(
            user_id=user.id,
            embedding_vector=[0.0] * 384,  # Default size for all-MiniLM-L6-v2
            model_version='all-MiniLM-L6-v2'
        )
        self.db.add(user_embedding)
        
        # Commit all changes
        self.db.commit()
        self.db.refresh(user)
        
        return user
    
    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """
        Authenticate user with username and password
        
        Args:
            username: User's username
            password: Plain text password
            
        Returns:
            User object if authentication successful, None otherwise
        """
        user = self.db.query(User).filter(
            User.username == username,
            User.is_active == True
        ).first()
        
        if not user:
            return None
        
        if not verify_password(password, user.password_hash):
            return None
        
        return user
    
    def create_user_token(self, user: User) -> str:
        """
        Create JWT token for authenticated user
        
        Args:
            user: User object
            
        Returns:
            JWT token string
        """
        token_data = {
            "sub": str(user.id),
            "username": user.username
        }
        access_token = create_access_token(data=token_data)
        return access_token
