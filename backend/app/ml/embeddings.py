import numpy as np
from sqlalchemy.orm import Session
from app.models.article import Article
from app.models.article_embedding import ArticleEmbedding
from app.models.user import User
from app.models.user_embedding import UserEmbedding
from app.models.user_interaction import UserInteraction
from app.ml.model_loader import get_model, get_embedding_dimension
from typing import List, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """Service for generating and managing embeddings"""
    
    def __init__(self, db: Session):
        self.db = db
        self.model = get_model()
        self.model_version = "all-MiniLM-L6-v2"
    
    def generate_article_embedding(
        self,
        article_id: str,
        title: str,
        summary: Optional[str] = None
    ) -> np.ndarray:
        """
        Generate embedding for an article
        
        Args:
            article_id: Article UUID
            title: Article title
            summary: Article summary (optional)
            
        Returns:
            Embedding vector as numpy array
        """
        # Combine title and summary
        text = title
        if summary:
            text = f"{title}. {summary}"
        
        # Generate embedding
        embedding = self.model.encode(text, convert_to_numpy=True)
        
        logger.info(f"Generated embedding for article {article_id}")
        return embedding
    
    def save_article_embedding(self, article_id: str, embedding: List[float]):
        """
        Save or update article embedding in database
        
        Args:
            article_id: Article UUID
            embedding: Embedding vector
        """
        try:
            # Check if embedding already exists
            existing = self.db.query(ArticleEmbedding).filter(
                ArticleEmbedding.article_id == article_id
            ).first()
            
            if existing:
                # Update existing
                existing.embedding_vector = embedding
                existing.model_version = self.model_version
                existing.created_at = datetime.utcnow()
            else:
                # Create new
                article_embedding = ArticleEmbedding(
                    article_id=article_id,
                    embedding_vector=embedding,
                    model_version=self.model_version
                )
                self.db.add(article_embedding)
            
            self.db.commit()
            logger.info(f"Saved embedding for article {article_id}")
        
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error saving article embedding: {str(e)}")
            raise
    
    def generate_user_embedding_from_interactions(
        self,
        user_id: str,
        max_articles: int = 50
    ) -> Optional[np.ndarray]:
        """
        Generate user embedding from their liked articles
        
        Args:
            user_id: User UUID
            max_articles: Maximum number of recent articles to consider
            
        Returns:
            Averaged embedding vector or None if no interactions
        """
        # Get user's liked articles (most recent first)
        liked_interactions = self.db.query(UserInteraction).filter(
            UserInteraction.user_id == user_id,
            UserInteraction.interaction_type == 'like'
        ).order_by(UserInteraction.created_at.desc()).limit(max_articles).all()
        
        if not liked_interactions:
            logger.warning(f"No liked articles found for user {user_id}")
            return None
        
        # Get article embeddings
        article_ids = [interaction.article_id for interaction in liked_interactions]
        embeddings = self.db.query(ArticleEmbedding).filter(
            ArticleEmbedding.article_id.in_(article_ids)
        ).all()
        
        if not embeddings:
            logger.warning(f"No embeddings found for user {user_id}'s liked articles")
            return None
        
        # Average all embeddings
        embedding_vectors = [np.array(emb.embedding_vector) for emb in embeddings]
        averaged_embedding = np.mean(embedding_vectors, axis=0)
        
        # Normalize
        normalized_embedding = self.normalize_vector(averaged_embedding)
        
        logger.info(f"Generated user embedding from {len(embeddings)} articles")
        return normalized_embedding
    
    def update_user_embedding(self, user_id: str, decay_factor: float = 0.7):
        """
        Update user embedding with decay factor
        
        Args:
            user_id: User UUID
            decay_factor: Weight for old embedding (0.0 to 1.0)
        """
        try:
            # Get current user embedding
            user_embedding = self.db.query(UserEmbedding).filter(
                UserEmbedding.user_id == user_id
            ).first()
            
            # Generate new embedding from recent likes
            new_embedding = self.generate_user_embedding_from_interactions(user_id)
            
            if new_embedding is None:
                logger.warning(f"Could not generate new embedding for user {user_id}")
                return
            
            if user_embedding:
                # Combine old and new with decay factor
                old_vector = np.array(user_embedding.embedding_vector)
                combined = (decay_factor * old_vector) + ((1 - decay_factor) * new_embedding)
                
                # Normalize
                normalized = self.normalize_vector(combined)
                
                # Update
                user_embedding.embedding_vector = normalized.tolist()
                user_embedding.model_version = self.model_version
                user_embedding.updated_at = datetime.utcnow()
            else:
                # Create new
                user_embedding = UserEmbedding(
                    user_id=user_id,
                    embedding_vector=new_embedding.tolist(),
                    model_version=self.model_version
                )
                self.db.add(user_embedding)
            
            self.db.commit()
            logger.info(f"Updated embedding for user {user_id}")
        
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating user embedding: {str(e)}")
            raise
    
    def normalize_vector(self, vector: np.ndarray) -> np.ndarray:
        """
        L2 normalize a vector
        
        Args:
            vector: Input vector
            
        Returns:
            Normalized vector
        """
        norm = np.linalg.norm(vector)
        if norm == 0:
            return vector
        return vector / norm
