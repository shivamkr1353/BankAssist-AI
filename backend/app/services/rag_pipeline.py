"""
RAG Pipeline — Orchestrates the complete Retrieval-Augmented Generation flow.

This module connects all the components:
1. Document ingestion: load → chunk → embed → store in ChromaDB
2. Question answering: embed question → search ChromaDB → build prompt → call LLM → return answer + sources
"""

from typing import Dict, List
from app.config import DOCUMENTS_DIR, INCIDENTS_DIR
from app.ingestion.loader import load_all_documents
from app.ingestion.chunker import chunk_documents
from app.ingestion.embedder import embed_texts, embed_query
from app.retrieval.retriever import (
    add_documents,
    query_documents,
    get_collection_count,
    reset_collection,
)
from app.llm.generator import generate_answer


def ingest_documents() -> Dict:
    """
    Run the full document ingestion pipeline:
    
    1. Load all documents from data/documents/ and data/incidents/
    2. Split them into chunks
    3. Generate embeddings for each chunk
    4. Store chunks + embeddings + metadata in ChromaDB
    
    Returns:
        Summary dict with counts of documents loaded and chunks stored.
    """
    print("=" * 50)
    print("Starting document ingestion...")
    print("=" * 50)
    
    # Step 1: Reset the collection for a clean re-ingestion
    print("\n1. Resetting ChromaDB collection...")
    reset_collection()
    
    # Step 2: Load documents
    print("\n2. Loading documents...")
    directories = [str(DOCUMENTS_DIR), str(INCIDENTS_DIR)]
    documents = load_all_documents(directories)
    print(f"   Loaded {len(documents)} documents.")
    
    if not documents:
        return {
            "status": "warning",
            "message": "No documents found in data directories.",
            "documents_loaded": 0,
            "chunks_stored": 0,
        }
    
    # Step 3: Chunk documents
    print("\n3. Chunking documents...")
    chunks = chunk_documents(documents)
    print(f"   Created {len(chunks)} chunks.")
    
    # Step 4: Generate embeddings
    print("\n4. Generating embeddings...")
    texts = [chunk["text"] for chunk in chunks]
    embeddings = embed_texts(texts)
    print(f"   Generated {len(embeddings)} embeddings.")
    
    # Step 5: Store in ChromaDB
    print("\n5. Storing in ChromaDB...")
    count = add_documents(chunks, embeddings)
    print(f"   Stored {count} chunks in ChromaDB.")
    
    print("\n" + "=" * 50)
    print("Ingestion complete!")
    print("=" * 50)
    
    return {
        "status": "success",
        "message": "Documents ingested successfully.",
        "documents_loaded": len(documents),
        "chunks_stored": count,
    }


def ask_question(question: str) -> Dict:
    """
    Run the full RAG question-answering pipeline:
    
    1. Generate an embedding for the user's question
    2. Search ChromaDB for the most similar chunks
    3. Pass the retrieved context + question to the LLM
    4. Return the answer and source information
    
    Args:
        question: The user's question string.
    
    Returns:
        Dict with 'answer' and 'sources'.
    """
    # Validate input
    if not question or not question.strip():
        return {
            "answer": "Please provide a question.",
            "sources": [],
        }
    
    # Check if ChromaDB has any documents
    doc_count = get_collection_count()
    if doc_count == 0:
        return {
            "answer": "The knowledge base is empty. Please run document ingestion first (POST /api/ingest).",
            "sources": [],
        }
    
    # Step 1: Embed the question
    # Uses the SAME embedding model as document ingestion
    question_embedding = embed_query(question)
    
    # Step 2: Search ChromaDB for relevant chunks
    results = query_documents(question_embedding)
    
    if not results:
        return {
            "answer": "No relevant information was found in the knowledge base for your question.",
            "sources": [],
        }
    
    # Step 3: Generate answer using LLM with retrieved context
    try:
        answer = generate_answer(question, results)
    except ValueError as e:
        answer = f"⚠️ Configuration Error: {str(e)}"
    except Exception as e:
        answer = f"⚠️ Generation Failed: {str(e)}"
    
    # Step 4: Format source information
    sources = []
    for result in results:
        sources.append({
            "source": result["metadata"].get("document_name", "Unknown"),
            "topic": result["metadata"].get("topic", "General"),
            "document_type": result["metadata"].get("document_type", "knowledge"),
            "chunk_preview": result["text"][:200] + "..." if len(result["text"]) > 200 else result["text"],
            "relevance_score": round(1 - result["distance"], 4) if result["distance"] is not None else None,
        })
    
    return {
        "answer": answer,
        "sources": sources,
    }
