from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.auth import UserCreate, UserLogin, Token
from app.services.auth_service import AuthService

router = APIRouter()


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """
    Register a new user
    
    - **username**: Unique username (3-50 chars, alphanumeric + underscore)
    - **password**: Password (min 6 chars)
    - **region_id**: User's region preference
    - **language_id**: User's language preference
    - **category_ids**: List of preferred categories (1-10 categories)
    
    Returns JWT access token
    """
    try:
        auth_service = AuthService(db)
        user = auth_service.register_user(user_data)
        access_token = auth_service.create_user_token(user)
        
        return Token(access_token=access_token, token_type="bearer")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )


@router.post("/login", response_model=Token)
async def login(
    credentials: UserLogin,
    db: Session = Depends(get_db)
):
    """
    Login with username and password
    
    - **username**: User's username
    - **password**: User's password
    
    Returns JWT access token
    """
    auth_service = AuthService(db)
    user = auth_service.authenticate_user(credentials.username, credentials.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = auth_service.create_user_token(user)
    return Token(access_token=access_token, token_type="bearer")
