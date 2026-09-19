"""
Embedder — Converts text into vector embeddings using sentence-transformers.

Uses the same model for both document chunks and user queries
to ensure consistent embedding space.
"""

from typing import List
from sentence_transformers import SentenceTransformer
from app.config import EMBEDDING_MODEL

# Global model instance — loaded once and reused
_model = None


def get_model() -> SentenceTransformer:
    """
    Load the embedding model (singleton pattern).
    The model is loaded once and reused for all subsequent calls.
    """
    global _model
    if _model is None:
        print(f"Loading embedding model: {EMBEDDING_MODEL}...")
        _model = SentenceTransformer(EMBEDDING_MODEL)
        print("Embedding model loaded.")
    return _model


def embed_texts(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings for a list of texts (used during document ingestion).
    
    Args:
        texts: List of text strings to embed.
    
    Returns:
        List of embedding vectors (each is a list of floats).
    """
    model = get_model()
    embeddings = model.encode(texts, show_progress_bar=True)
    return embeddings.tolist()


def embed_query(query: str) -> List[float]:
    """
    Generate an embedding for a single query (used during question answering).
    
    IMPORTANT: Uses the SAME model as embed_texts to ensure
    the query and documents are in the same embedding space.
    
    Args:
        query: The user's question.
    
    Returns:
        A single embedding vector (list of floats).
    """
    model = get_model()
    embedding = model.encode(query)
    return embedding.tolist()
