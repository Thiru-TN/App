from sentence_transformers import SentenceTransformer
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# Global model instance
_model = None
_model_name = settings.EMBEDDING_MODEL


def get_model() -> SentenceTransformer:
    """
    Get or load the sentence transformer model (singleton pattern)
    
    Returns:
        SentenceTransformer model instance
    """
    global _model
    
    if _model is None:
        logger.info(f"Loading model: {_model_name}")
        _model = SentenceTransformer(_model_name)
        logger.info("Model loaded successfully")
    
    return _model


def get_embedding_dimension() -> int:
    """
    Get the embedding dimension for the current model
    
    Returns:
        Embedding dimension size
    """
    return settings.EMBEDDING_DIMENSION
