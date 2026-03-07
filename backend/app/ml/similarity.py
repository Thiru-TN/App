import numpy as np
from typing import List, Tuple
import math


def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """
    Compute cosine similarity between two vectors
    
    Args:
        vec1: First vector
        vec2: Second vector
        
    Returns:
        Cosine similarity score (0.0 to 1.0)
    """
    # Convert to numpy arrays
    v1 = np.array(vec1)
    v2 = np.array(vec2)
    
    # Compute dot product
    dot_product = np.dot(v1, v2)
    
    # Compute magnitudes
    magnitude1 = np.linalg.norm(v1)
    magnitude2 = np.linalg.norm(v2)
    
    # Handle zero division
    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0
    
    # Return cosine similarity
    return float(dot_product / (magnitude1 * magnitude2))


def batch_cosine_similarity(
    query_vector: List[float],
    vectors: List[List[float]]
) -> List[float]:
    """
    Compute cosine similarities between query vector and multiple vectors
    
    Args:
        query_vector: Query vector
        vectors: List of vectors to compare against
        
    Returns:
        List of similarity scores
    """
    if not vectors:
        return []
    
    # Convert to numpy arrays
    query = np.array(query_vector)
    matrix = np.array(vectors)
    
    # Normalize query vector
    query_norm = query / (np.linalg.norm(query) + 1e-10)
    
    # Normalize all vectors
    matrix_norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    matrix_normalized = matrix / (matrix_norms + 1e-10)
    
    # Compute dot products (cosine similarities)
    similarities = np.dot(matrix_normalized, query_norm)
    
    return similarities.tolist()


def normalize_vector(vector: List[float]) -> List[float]:
    """
    L2 normalize a vector
    
    Args:
        vector: Input vector
        
    Returns:
        Normalized vector
    """
    vec = np.array(vector)
    norm = np.linalg.norm(vec)
    
    if norm == 0:
        return vector
    
    normalized = vec / norm
    return normalized.tolist()


def euclidean_distance(vec1: List[float], vec2: List[float]) -> float:
    """
    Compute Euclidean distance between two vectors
    
    Args:
        vec1: First vector
        vec2: Second vector
        
    Returns:
        Euclidean distance
    """
    v1 = np.array(vec1)
    v2 = np.array(vec2)
    
    return float(np.linalg.norm(v1 - v2))


def rank_by_similarity(
    query_vector: List[float],
    items: List[Tuple[str, List[float]]],
    top_k: int = 20
) -> List[Tuple[str, float]]:
    """
    Rank items by similarity to query vector
    
    Args:
        query_vector: Query vector
        items: List of (item_id, embedding) tuples
        top_k: Number of top results to return
        
    Returns:
        List of (item_id, similarity_score) tuples, sorted by score descending
    """
    if not items:
        return []
    
    # Extract IDs and vectors
    item_ids = [item[0] for item in items]
    vectors = [item[1] for item in items]
    
    # Compute similarities
    similarities = batch_cosine_similarity(query_vector, vectors)
    
    # Combine IDs with scores
    scored_items = list(zip(item_ids, similarities))
    
    # Sort by score descending
    scored_items.sort(key=lambda x: x[1], reverse=True)
    
    # Return top_k
    return scored_items[:top_k]
