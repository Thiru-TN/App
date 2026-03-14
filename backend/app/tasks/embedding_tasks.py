# Optional Celery import
try:
    from celery import shared_task
    CELERY_AVAILABLE = True
except ImportError:
    CELERY_AVAILABLE = False
    # Create a dummy decorator if Celery is not available
    def shared_task(*args, **kwargs):
        def decorator(func):
            return func
        return decorator

from app.core.database import SessionLocal
from app.ml.embeddings import EmbeddingGenerator
from app.models.article import Article
from typing import List
import logging

logger = logging.getLogger(__name__)


@shared_task(name="ml.generate_article_embedding")
def generate_article_embedding(article_id: str):
    """
    Generate and save embedding for an article
    
    Args:
        article_id: Article UUID
        
    Returns:
        Success status
    """
    db = SessionLocal()
    try:
        # Get article
        article = db.query(Article).filter(Article.id == article_id).first()
        if not article:
            logger.error(f"Article not found: {article_id}")
            return {"status": "error", "message": "Article not found"}
        
        # Generate embedding
        generator = EmbeddingGenerator(db)
        embedding = generator.generate_article_embedding(
            article_id=article.id,
            title=article.title,
            summary=article.summary
        )
        
        # Save embedding
        generator.save_article_embedding(article.id, embedding.tolist())
        
        logger.info(f"Successfully generated embedding for article {article_id}")
        return {"status": "success", "article_id": article_id}
    
    except Exception as e:
        logger.error(f"Error generating article embedding: {str(e)}")
        return {"status": "error", "message": str(e)}
    finally:
        db.close()


@shared_task(name="ml.update_user_embedding")
def update_user_embedding(user_id: str, decay_factor: float = 0.7):
    """
    Update user embedding based on their interactions
    
    Args:
        user_id: User UUID
        decay_factor: Weight for old embedding
        
    Returns:
        Success status
    """
    db = SessionLocal()
    try:
        generator = EmbeddingGenerator(db)
        generator.update_user_embedding(user_id, decay_factor)
        
        logger.info(f"Successfully updated embedding for user {user_id}")
        return {"status": "success", "user_id": user_id}
    
    except Exception as e:
        logger.error(f"Error updating user embedding: {str(e)}")
        return {"status": "error", "message": str(e)}
    finally:
        db.close()


@shared_task(name="ml.batch_update_user_embeddings")
def batch_update_user_embeddings(user_ids: List[str], decay_factor: float = 0.7):
    """
    Update embeddings for multiple users in batch
    
    Args:
        user_ids: List of user UUIDs
        decay_factor: Weight for old embeddings
        
    Returns:
        Summary of results
    """
    db = SessionLocal()
    success_count = 0
    error_count = 0
    
    try:
        generator = EmbeddingGenerator(db)
        
        for user_id in user_ids:
            try:
                generator.update_user_embedding(user_id, decay_factor)
                success_count += 1
            except Exception as e:
                logger.error(f"Error updating user {user_id}: {str(e)}")
                error_count += 1
        
        logger.info(
            f"Batch update completed: {success_count} success, {error_count} errors"
        )
        return {
            "status": "completed",
            "success_count": success_count,
            "error_count": error_count,
            "total": len(user_ids)
        }
    
    except Exception as e:
        logger.error(f"Fatal error in batch update: {str(e)}")
        return {"status": "error", "message": str(e)}
    finally:
        db.close()
