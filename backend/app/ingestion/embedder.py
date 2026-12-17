"""
Embedder — Converts text into 384-dimensional vector embeddings using sentence-transformers.

Uses the same model (all-MiniLM-L6-v2) for both document chunks and user queries
to ensure a consistent embedding space.
"""

from typing import List
from sentence_transformers import SentenceTransformer
from app.config import EMBEDDING_MODEL

# Global model instance — loaded once and reused
_model = None


def get_model() -> SentenceTransformer:
    """Load the embedding model (singleton pattern)."""
    global _model
    if _model is None:
        print(f"Loading embedding model: {EMBEDDING_MODEL}...")
        _model = SentenceTransformer(EMBEDDING_MODEL)
        print("Embedding model loaded.")
    return _model


def embed_texts(texts: List[str]) -> List[List[float]]:
    """Generate embeddings for a list of document chunk texts."""
    if not texts:
        return []
    model = get_model()
    embeddings = model.encode(texts, show_progress_bar=False)
    return embeddings.tolist()


def embed_query(query: str) -> List[float]:
    """Generate an embedding for a single query using the same model."""
    model = get_model()
    embedding = model.encode(query)
    return embedding.tolist()
