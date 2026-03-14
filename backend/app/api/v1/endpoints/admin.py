from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from typing import Dict, Any
import json
from app.core.config import settings

# Optional imports for RSS ingestion (requires Redis + Celery)
try:
    from app.ingestion.scheduler import fetch_all_feeds, cleanup_old_exclusions
    import redis
    CELERY_AVAILABLE = True
except ImportError:
    CELERY_AVAILABLE = False

router = APIRouter()

# Redis client for storing ingestion stats (only if available)
if CELERY_AVAILABLE:
    try:
        redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
    except:
        redis_client = None
else:
    redis_client = None


@router.post("/ingest", response_model=Dict[str, Any])
async def trigger_ingestion(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Manually trigger RSS feed ingestion
    
    Requires authentication. In production, add admin role check.
    
    Returns:
        Status message with task ID
    """
    if not CELERY_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="RSS ingestion requires Redis and Celery to be installed and configured"
        )
    
    # TODO: Add admin check
    # if not current_user.is_admin:
    #     raise HTTPException(
    #         status_code=status.HTTP_403_FORBIDDEN,
    #         detail="Admin access required"
    #     )
    
    try:
        # Trigger async task
        task = fetch_all_feeds.delay()
        
        return {
            "status": "Ingestion started",
            "task_id": task.id,
            "message": "RSS feed ingestion has been triggered. Check status endpoint for results."
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start ingestion: {str(e)}"
        )


@router.get("/ingest/status", response_model=Dict[str, Any])
async def ingestion_status(
    current_user: User = Depends(get_current_user)
):
    """
    Get last ingestion statistics
    
    Returns:
        Last ingestion summary from Redis cache
    """
    if not CELERY_AVAILABLE or not redis_client:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="RSS ingestion requires Redis and Celery to be installed and configured"
        )
    
    try:
        # Get last ingestion stats from Redis
        last_stats = redis_client.get('last_ingestion_stats')
        
        if not last_stats:
            return {
                "status": "no_data",
                "message": "No ingestion has been run yet"
            }
        
        stats = json.loads(last_stats)
        return stats
    
    except redis.RedisError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve status: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error: {str(e)}"
        )


@router.post("/cleanup-exclusions", response_model=Dict[str, Any])
async def trigger_cleanup(
    current_user: User = Depends(get_current_user)
):
    """
    Manually trigger cleanup of expired article exclusions
    
    Returns:
        Status message with task ID
    """
    try:
        # Trigger async task
        task = cleanup_old_exclusions.delay()
        
        return {
            "status": "Cleanup started",
            "task_id": task.id,
            "message": "Exclusion cleanup has been triggered."
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start cleanup: {str(e)}"
        )


@router.get("/tasks/{task_id}", response_model=Dict[str, Any])
async def get_task_status(
    task_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Get status of a Celery task
    
    Args:
        task_id: Celery task ID
        
    Returns:
        Task status and result
    """
    from celery.result import AsyncResult
    from app.tasks.celery_app import celery_app
    
    try:
        task_result = AsyncResult(task_id, app=celery_app)
        
        response = {
            "task_id": task_id,
            "status": task_result.status,
            "ready": task_result.ready(),
        }
        
        if task_result.ready():
            if task_result.successful():
                response["result"] = task_result.result
            else:
                response["error"] = str(task_result.info)
        
        return response
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get task status: {str(e)}"
        )
