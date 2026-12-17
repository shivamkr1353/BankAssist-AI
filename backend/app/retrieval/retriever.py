"""
Retriever — Manages ChromaDB vector store operations for BankAssist AI.

Handles:
- Creating/getting the banking_knowledge collection
- Adding document chunks with embeddings and banking metadata
- Querying for similar chunks (with optional category/document filters)
- Deleting chunks for a specific document
"""

import chromadb
from typing import Dict, List, Optional
from app.config import CHROMA_DIR, COLLECTION_NAME, TOP_K


_client = None
_collection = None


def get_client() -> chromadb.PersistentClient:
    """Get or create the ChromaDB persistent client."""
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=CHROMA_DIR)
    return _client


def get_collection():
    """Get or create the ChromaDB collection for banking knowledge."""
    global _collection
    if _collection is None:
        client = get_client()
        _collection = client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={
                "hnsw:space": "cosine",
                "description": "Banking knowledge base for BankAssist AI",
            },
        )
    return _collection


def add_documents(chunks: List[Dict], embeddings: List[List[float]]) -> int:
    """
    Add document chunks and embeddings to ChromaDB.

    ChromaDB metadata values must be str, int, float, or bool (never None).
    """
    if not chunks:
        return 0

    collection = get_collection()

    ids = []
    documents = []
    metadatas = []

    for i, chunk in enumerate(chunks):
        raw_meta = chunk["metadata"]
        chunk_id = raw_meta.get("chunk_id", f"chunk_{i}")
        ids.append(chunk_id)
        documents.append(chunk["text"])

        meta: Dict = {
            "document_id": str(raw_meta.get("document_id", "")),
            "document_name": str(raw_meta.get("document_name", "")),
            "banking_category": str(raw_meta.get("banking_category", "Customer Service and Banking FAQs")),
            "topic": str(raw_meta.get("banking_category", raw_meta.get("topic", ""))),
            "source": str(raw_meta.get("source", "")),
            "upload_date": str(raw_meta.get("upload_date", "")),
            "file_type": str(raw_meta.get("file_type", "")),
            "document_type": str(raw_meta.get("document_type", "brochure")),
            "is_default": bool(raw_meta.get("is_default", True)),
            "chunk_index": int(raw_meta.get("chunk_index", 0)),
            "total_chunks": int(raw_meta.get("total_chunks", 1)),
        }

        page_num = raw_meta.get("page_number")
        if isinstance(page_num, int) and page_num > 0:
            meta["page_number"] = page_num

        metadatas.append(meta)

    batch_size = 100
    for start in range(0, len(ids), batch_size):
        end = start + batch_size
        collection.upsert(
            ids=ids[start:end],
            documents=documents[start:end],
            embeddings=embeddings[start:end],
            metadatas=metadatas[start:end],
        )

    return len(ids)


def query_documents(
    query_embedding: List[float],
    top_k: Optional[int] = None,
    where: Optional[Dict] = None,
) -> List[Dict]:
    """
    Search ChromaDB for the most similar document chunks.
    Supports optional metadata filtering via 'where'.
    """
    if top_k is None:
        top_k = TOP_K

    collection = get_collection()
    total = collection.count()
    if total == 0:
        return []

    query_kwargs: Dict = {
        "query_embeddings": [query_embedding],
        "n_results": min(top_k, total),
        "include": ["documents", "metadatas", "distances"],
    }
    if where:
        query_kwargs["where"] = where

    try:
        results = collection.query(**query_kwargs)
    except Exception:
        # Fallback if filtered query requests more results than matching items
        if where:
            matched = collection.get(where=where, include=[])
            match_count = len(matched.get("ids") or [])
            if match_count == 0:
                return []
            query_kwargs["n_results"] = min(top_k, match_count)
            results = collection.query(**query_kwargs)
        else:
            raise

    formatted: List[Dict] = []
    if results and results["documents"] and results["documents"][0]:
        for i in range(len(results["documents"][0])):
            formatted.append({
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i],
            })

    return formatted


def delete_document_chunks(document_id: str) -> int:
    """Delete all chunks associated with a document_id from ChromaDB."""
    collection = get_collection()
    existing = collection.get(where={"document_id": document_id}, include=[])
    ids = existing.get("ids") or []
    if not ids:
        return 0
    collection.delete(where={"document_id": document_id})
    return len(ids)


def list_indexed_documents_summary() -> Dict[str, Dict]:
    """Aggregate indexed document metadata and chunk counts directly from ChromaDB."""
    collection = get_collection()
    if collection.count() == 0:
        return {}

    data = collection.get(include=["metadatas"])
    docs: Dict[str, Dict] = {}

    for meta in data.get("metadatas") or []:
        doc_id = meta.get("document_id") or meta.get("document_name")
        if not doc_id:
            continue
        if doc_id not in docs:
            docs[doc_id] = {
                "id": doc_id,
                "document_name": meta.get("document_name", "Unknown"),
                "banking_category": meta.get("banking_category", "Customer Service and Banking FAQs"),
                "source": meta.get("source", "Knowledge Base"),
                "upload_date": meta.get("upload_date", ""),
                "file_type": meta.get("file_type", ""),
                "is_default": bool(meta.get("is_default", True)),
                "chunk_count": 0,
            }
        docs[doc_id]["chunk_count"] += 1

    return docs


def get_collection_count() -> int:
    """Get the total number of chunks in the collection."""
    collection = get_collection()
    return collection.count()


def reset_collection():
    """Delete and recreate the collection (useful for clean re-ingestion)."""
    global _collection
    client = get_client()
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    _collection = None
    return get_collection()
