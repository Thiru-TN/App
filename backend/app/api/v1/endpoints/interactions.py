from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user, get_db
from app.services.interaction_service import InteractionService
from app.schemas.interaction import (
    InteractionCreate,
    InteractionResponse,
    InteractionCheckResponse
)
from app.models.user import User

router = APIRouter()


@router.post("", response_model=InteractionResponse, status_code=status.HTTP_201_CREATED)
async def create_interaction(
    interaction: InteractionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Record a user interaction with an article
    
    Args:
        interaction: Interaction data (article_id, type, time_spent)
        
    Returns:
        Created interaction object
    """
    try:
        service = InteractionService(db)
        result = service.record_interaction(
            user_id=str(current_user.id),
            article_id=str(interaction.article_id),
            interaction_type=interaction.interaction_type,
            time_spent=interaction.time_spent_seconds
        )
        
        return InteractionResponse(
            id=result.id,
            user_id=result.user_id,
            article_id=result.article_id,
            interaction_type=result.interaction_type,
            time_spent_seconds=result.time_spent_seconds,
            created_at=result.created_at
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to record interaction: {str(e)}"
        )


@router.delete("/{article_id}/{interaction_type}")
async def delete_interaction(
    article_id: str,
    interaction_type: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Undo/delete an interaction
    
    Args:
        article_id: Article UUID
        interaction_type: Type of interaction to undo
        
    Returns:
        Success message
    """
    try:
        service = InteractionService(db)
        service.undo_interaction(
            user_id=str(current_user.id),
            article_id=article_id,
            interaction_type=interaction_type
        )
        
        return {"message": "Interaction deleted successfully"}
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete interaction: {str(e)}"
        )


@router.get("/check/{article_id}", response_model=InteractionCheckResponse)
async def check_interaction(
    article_id: str,
    interaction_type: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Check if user has a specific interaction with an article
    
    Args:
        article_id: Article UUID
        interaction_type: Type of interaction to check
        
    Returns:
        Whether interaction exists
    """
    try:
        service = InteractionService(db)
        
        # Get the interaction if it exists
        interaction = db.query(UserInteraction).filter(
            UserInteraction.user_id == current_user.id,
            UserInteraction.article_id == article_id,
            UserInteraction.interaction_type == interaction_type
        ).first()
        
        return InteractionCheckResponse(
            exists=interaction is not None,
            interaction_id=interaction.id if interaction else None
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check interaction: {str(e)}"
        )
