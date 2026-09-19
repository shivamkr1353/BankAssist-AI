"""
FastAPI Application — API endpoints for the SAP Intelligence & Knowledge Navigator.

Endpoints:
- POST /api/query    — Ask a question (runs the RAG pipeline)
- POST /api/ingest   — Trigger document ingestion
- GET  /api/health   — Health check
- GET  /api/stats    — Collection statistics
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional

from app.services.rag_pipeline import ask_question, ingest_documents
from app.retrieval.retriever import get_collection_count

# --- FastAPI App ---
app = FastAPI(
    title="SAP Intelligence & Knowledge Navigator",
    description="RAG-powered SAP knowledge and troubleshooting assistant",
    version="1.0.0",
)

# --- CORS Configuration ---
# Allow the React frontend dev server to make API calls
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Request/Response Models ---
class QueryRequest(BaseModel):
    """Request body for the /api/query endpoint."""
    question: str = Field(..., min_length=1, description="The SAP-related question to answer")


class QueryResponse(BaseModel):
    """Response body for the /api/query endpoint."""
    answer: str
    sources: list


class IngestResponse(BaseModel):
    """Response body for the /api/ingest endpoint."""
    status: str
    message: str
    documents_loaded: int
    chunks_stored: int


class HealthResponse(BaseModel):
    """Response body for the /api/health endpoint."""
    status: str
    collection_count: int


# --- Endpoints ---

@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.
    Returns the API status and number of documents in ChromaDB.
    """
    try:
        count = get_collection_count()
        return HealthResponse(status="healthy", collection_count=count)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")


@app.post("/api/ingest", response_model=IngestResponse)
async def ingest():
    """
    Trigger document ingestion.
    
    Loads all documents from data/documents/ and data/incidents/,
    chunks them, generates embeddings, and stores them in ChromaDB.
    """
    try:
        result = ingest_documents()
        return IngestResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")


@app.post("/api/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """
    Ask a question about SAP.
    
    The RAG pipeline:
    1. Embeds the question
    2. Searches ChromaDB for relevant chunks
    3. Sends context + question to the LLM
    4. Returns the answer + source documents
    """
    try:
        result = ask_question(request.question)
        return QueryResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")


@app.get("/api/stats")
async def stats():
    """
    Get statistics about the knowledge base.
    """
    try:
        count = get_collection_count()
        return {
            "total_chunks": count,
            "status": "ready" if count > 0 else "empty",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Stats failed: {str(e)}")
