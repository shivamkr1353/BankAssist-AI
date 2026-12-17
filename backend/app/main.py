"""
FastAPI Application — API endpoints for BankAssist AI – Banking Intelligence & Sales Copilot.

Endpoints:
- POST   /api/chat               — Conversational banking knowledge assistant
- POST   /api/query              — Backward-compatible alias for /api/chat
- POST   /api/ingest             — Upload a PDF/MD/TXT document OR sync data directories
- GET    /api/documents          — List indexed banking documents & categories
- DELETE /api/documents/{id}     — Delete a document safely from ChromaDB
- POST   /api/compare            — Compare two banking products
- POST   /api/sales/objection    — Ethical sales objection handler
- POST   /api/customer/analyze   — Educational customer requirement analyzer
- POST   /api/customer/summarize — Customer interaction notes summarizer
- GET    /api/dashboard          — Real-time dashboard summary (docs, categories, queries)
- GET    /api/health             — Health & configuration status check
"""

import logging
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.config import BANKING_CATEGORIES, LLM_API_KEY, UPLOADS_DIR
from app.retrieval.retriever import get_collection_count
from app.services.rag_pipeline import (
    analyze_customer_requirements,
    ask_question,
    compare_products,
    delete_document,
    get_dashboard_summary,
    handle_sales_objection,
    ingest_documents,
    ingest_uploaded_file,
    list_documents,
    summarize_customer_interaction,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="BankAssist AI – Banking Intelligence & Sales Copilot",
    description=(
        "RAG-powered banking knowledge assistant and sales copilot built with "
        "FastAPI, ChromaDB, sentence-transformers (all-MiniLM-L6-v2), and Gemini API."
    ),
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Pydantic Request/Response Models ---

class ChatMessage(BaseModel):
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1500, description="Banking question to answer")
    category: Optional[str] = Field(default=None, description="Optional banking category filter")
    history: Optional[List[ChatMessage]] = Field(default=None, description="Recent chat turns")


class ChatResponse(BaseModel):
    answer: str
    sources: list
    retrieved_count: int = 0


class IngestResponse(BaseModel):
    status: str
    message: str
    documents_loaded: int
    chunks_stored: int
    document: Optional[dict] = None


class CompareRequest(BaseModel):
    product_a: str = Field(..., min_length=2, max_length=120)
    product_b: str = Field(..., min_length=2, max_length=120)


class ObjectionRequest(BaseModel):
    objection: str = Field(..., min_length=3, max_length=1000)
    product_context: Optional[str] = Field(default=None, max_length=120)


class CustomerAnalyzeRequest(BaseModel):
    customer_type: str = Field(..., min_length=2, max_length=120)
    monthly_income: Optional[str] = Field(default="", max_length=80)
    requirement: str = Field(..., min_length=3, max_length=500)
    existing_relationship: str = Field(..., min_length=2, max_length=200)
    priority: str = Field(..., min_length=2, max_length=250)
    additional_notes: Optional[str] = Field(default="", max_length=1000)


class CustomerSummarizeRequest(BaseModel):
    notes: str = Field(..., min_length=10, max_length=5000)


class HealthResponse(BaseModel):
    status: str
    collection_count: int
    document_count: int
    categories_count: int
    llm_configured: bool


# --- Endpoints ---

@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Return API health, indexed chunk/document counts, and LLM configuration flag."""
    try:
        chunk_count = get_collection_count()
        docs_info = list_documents()
        return HealthResponse(
            status="healthy",
            collection_count=chunk_count,
            document_count=docs_info["total_documents"],
            categories_count=len(BANKING_CATEGORIES),
            llm_configured=bool(LLM_API_KEY and LLM_API_KEY != "your_gemini_api_key_here"),
        )
    except Exception as exc:
        logger.exception("Health check failed")
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(exc)}")


@app.get("/api/dashboard")
async def dashboard_summary():
    """Return real-time dashboard statistics, recent uploads, and recent queries."""
    try:
        return get_dashboard_summary()
    except Exception as exc:
        logger.exception("Dashboard fetch failed")
        raise HTTPException(status_code=500, detail=f"Failed to load dashboard data: {str(exc)}")


@app.get("/api/stats")
async def stats():
    """Compatibility stats endpoint."""
    try:
        count = get_collection_count()
        return {"total_chunks": count, "status": "ready" if count > 0 else "empty"}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Stats failed: {str(exc)}")


@app.post("/api/chat", response_model=ChatResponse)
@app.post("/api/query", response_model=ChatResponse, include_in_schema=False)
async def chat(request: ChatRequest):
    """Answer a banking question using ChromaDB semantic retrieval and Gemini."""
    try:
        history_dicts = [m.model_dump() for m in request.history] if request.history else None
        result = ask_question(
            question=request.question,
            category=request.category,
            history=history_dicts,
        )
        return ChatResponse(**result)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except Exception as exc:
        logger.exception("Chat endpoint failed")
        raise HTTPException(status_code=500, detail=f"Chat request failed: {str(exc)}")


@app.post("/api/ingest", response_model=IngestResponse)
async def ingest(
    file: Optional[UploadFile] = File(default=None),
    banking_category: Optional[str] = Form(default=None),
    source: Optional[str] = Form(default=None),
):
    """
    Ingest a single uploaded PDF/MD/TXT document into ChromaDB,
    or re-index all documents in data/documents/ and data/uploads/ when no file is sent.
    """
    try:
        if file is not None:
            filename = Path(file.filename or "").name
            ext = Path(filename).suffix.lower()
            if ext not in {".pdf", ".md", ".txt"}:
                raise HTTPException(
                    status_code=400,
                    detail="Unsupported file format. Please upload a .pdf, .md, or .txt file.",
                )

            UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
            safe_filename = "".join(
                ch if ch.isalnum() or ch in ("-", "_", ".") else "_" for ch in filename
            )
            dest_path = UPLOADS_DIR / safe_filename

            content = await file.read()
            if not content:
                raise HTTPException(status_code=400, detail="Uploaded file is empty.")
            if len(content) > 15 * 1024 * 1024:
                raise HTTPException(status_code=400, detail="File exceeds 15 MB limit.")

            dest_path.write_bytes(content)
            result = ingest_uploaded_file(
                file_path=dest_path,
                original_filename=filename,
                banking_category=banking_category,
                source=source,
            )
            return IngestResponse(**result)

        result = ingest_documents()
        return IngestResponse(**result)
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        logger.exception("Ingestion failed")
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(exc)}")


@app.get("/api/documents")
async def get_documents():
    """List all indexed documents, chunk counts, and supported banking categories."""
    try:
        return list_documents()
    except Exception as exc:
        logger.exception("Listing documents failed")
        raise HTTPException(status_code=500, detail=f"Failed to list documents: {str(exc)}")


@app.delete("/api/documents/{document_id}")
async def remove_document(document_id: str):
    """Delete a document and its chunks from the vector database."""
    try:
        return delete_document(document_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        logger.exception("Deleting document failed")
        raise HTTPException(status_code=500, detail=f"Failed to delete document: {str(exc)}")


@app.post("/api/compare")
async def compare(request: CompareRequest):
    """Compare two banking products across structured criteria using retrieved docs."""
    if request.product_a.strip().lower() == request.product_b.strip().lower():
        raise HTTPException(status_code=400, detail="Please select two different products to compare.")
    try:
        return compare_products(request.product_a.strip(), request.product_b.strip())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except Exception as exc:
        logger.exception("Comparison failed")
        raise HTTPException(status_code=500, detail=f"Comparison failed: {str(exc)}")


@app.post("/api/sales/objection")
async def sales_objection(request: ObjectionRequest):
    """Generate an ethical, document-grounded sales objection handling response."""
    try:
        return handle_sales_objection(
            objection=request.objection.strip(),
            product_context=request.product_context.strip() if request.product_context else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except Exception as exc:
        logger.exception("Objection handling failed")
        raise HTTPException(status_code=500, detail=f"Objection handling failed: {str(exc)}")


@app.post("/api/customer/analyze")
async def customer_analyze(request: CustomerAnalyzeRequest):
    """Analyze a synthetic customer scenario for educational product discovery."""
    try:
        return analyze_customer_requirements(request.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except Exception as exc:
        logger.exception("Customer requirement analysis failed")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(exc)}")


@app.post("/api/customer/summarize")
async def customer_summarize(request: CustomerSummarizeRequest):
    """Generate a structured, copyable summary from customer interaction notes."""
    try:
        return summarize_customer_interaction(request.notes.strip())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except Exception as exc:
        logger.exception("Interaction summarization failed")
        raise HTTPException(status_code=500, detail=f"Summarization failed: {str(exc)}")
