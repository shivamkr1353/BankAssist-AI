"""
Retriever — Manages ChromaDB vector store operations.

Handles:
- Creating/getting the collection
- Adding document chunks with embeddings and metadata
- Querying for similar documents (semantic search)
"""

import chromadb
from typing import List, Dict, Optional
from app.config import CHROMA_DIR, COLLECTION_NAME, TOP_K


# Global ChromaDB client — initialized once
_client = None
_collection = None


def get_client() -> chromadb.PersistentClient:
    """Get or create the ChromaDB persistent client."""
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=CHROMA_DIR)
    return _client


def get_collection():
    """
    Get or create the ChromaDB collection for SAP knowledge.
    
    The collection stores:
    - chunk text (documents)
    - embedding vectors
    - metadata (source, topic, chunk_id, etc.)
    """
    global _collection
    if _collection is None:
        client = get_client()
        _collection = client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"description": "SAP knowledge base for RAG"}
        )
    return _collection


def add_documents(chunks: List[Dict], embeddings: List[List[float]]) -> int:
    """
    Add document chunks to ChromaDB.
    
    Args:
        chunks: List of chunk dicts with 'text' and 'metadata'.
        embeddings: Corresponding embedding vectors.
    
    Returns:
        Number of chunks added.
    """
    collection = get_collection()
    
    # Prepare data for ChromaDB
    ids = []
    documents = []
    metadatas = []
    
    for i, chunk in enumerate(chunks):
        chunk_id = chunk["metadata"].get("chunk_id", f"chunk_{i}")
        ids.append(chunk_id)
        documents.append(chunk["text"])
        
        # ChromaDB metadata must be flat (str, int, float, bool)
        meta = {
            "source": chunk["metadata"].get("source", ""),
            "document_name": chunk["metadata"].get("document_name", ""),
            "topic": chunk["metadata"].get("topic", ""),
            "document_type": chunk["metadata"].get("document_type", ""),
            "chunk_index": chunk["metadata"].get("chunk_index", 0),
            "total_chunks": chunk["metadata"].get("total_chunks", 1),
        }
        metadatas.append(meta)
    
    # Add to collection in batches (ChromaDB has a batch limit)
    batch_size = 100
    for start in range(0, len(ids), batch_size):
        end = start + batch_size
        collection.add(
            ids=ids[start:end],
            documents=documents[start:end],
            embeddings=embeddings[start:end],
            metadatas=metadatas[start:end],
        )
    
    return len(ids)


def query_documents(query_embedding: List[float], top_k: Optional[int] = None) -> List[Dict]:
    """
    Search ChromaDB for the most similar document chunks.
    
    Args:
        query_embedding: The embedding vector of the user's question.
        top_k: Number of results to return (defaults to config TOP_K).
    
    Returns:
        List of result dicts with:
        - text: the chunk text
        - metadata: source info
        - distance: similarity distance (lower = more similar)
    """
    if top_k is None:
        top_k = TOP_K
    
    collection = get_collection()
    
    # Check if collection has any documents
    if collection.count() == 0:
        return []
    
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )
    
    # Format results into a clean list
    formatted = []
    if results and results["documents"] and results["documents"][0]:
        for i in range(len(results["documents"][0])):
            formatted.append({
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i],
            })
    
    return formatted


def get_collection_count() -> int:
    """Get the number of documents in the collection."""
    collection = get_collection()
    return collection.count()


def reset_collection():
    """Delete and recreate the collection (useful for re-ingestion)."""
    global _collection
    client = get_client()
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    _collection = None
    return get_collection()
