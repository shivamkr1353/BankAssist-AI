# Architecture — BankAssist AI (Banking Intelligence & Sales Copilot)

## System Architecture

BankAssist AI reuses the modular RAG architecture of the original application and extends it with banking metadata tracking, PDF page-number extraction, category-filtered semantic search, and structured sales/customer copilot endpoints.

## High-Level Architecture

```mermaid
graph TB
    User["Banking Sales Executive / RM"] -->|Browser UI| Frontend["React + Vite Frontend<br>(Enterprise Light Theme)"]
    Frontend -->|REST API| Backend["FastAPI Backend<br>(Port 8000)"]
    Backend --> Embedder["Embedder<br>sentence-transformers<br>all-MiniLM-L6-v2 (384-dim)"]
    Embedder -->|Query Vector| ChromaDB["ChromaDB Vector Store<br>(banking_knowledge collection)"]
    ChromaDB -->|Top-K Chunks + Metadata| Pipeline["RAG Pipeline<br>rag_pipeline.py"]
    Pipeline -->|Grounded Prompt| LLM["Gemini API<br>gemini-3.1-flash-lite-preview"]
    LLM -->|Answer / Structured JSON| Pipeline
    Pipeline -->|Response + Source Citations| Backend
    Backend -->|JSON| Frontend
```

## Document Ingestion Flow

```mermaid
graph LR
    A["Banking Documents<br>(PDF, MD, TXT)"] --> B["loader.py<br>Text & Per-Page PDF Extraction"]
    B --> C["chunker.py<br>500-char Chunks, 50 Overlap<br>+ Page Number Metadata"]
    C --> D["embedder.py<br>384-dim Embeddings<br>all-MiniLM-L6-v2"]
    D --> E["retriever.py<br>ChromaDB Storage & Registry"]
```

## Component Responsibilities

| Component | File | Responsibility |
|---|---|---|
| Config | `backend/app/config.py` | Environment variables, paths, 10 banking categories |
| Loader | `backend/app/ingestion/loader.py` | Read TXT/MD/PDF files, extract per-page PDF text, assign category/source/date |
| Chunker | `backend/app/ingestion/chunker.py` | Clean text, split into 500-char chunks with 50-char overlap, preserve page numbers |
| Embedder | `backend/app/ingestion/embedder.py` | Singleton `all-MiniLM-L6-v2` embedder for chunks and queries |
| Retriever | `backend/app/retrieval/retriever.py` | ChromaDB cosine collection CRUD, metadata filtering, safe document deletion |
| Generator | `backend/app/llm/generator.py` | Grounded Q&A, Product Comparison, Objection Handling, Requirement Analysis, Summarizer |
| Pipeline | `backend/app/services/rag_pipeline.py` | Orchestrates ingestion, PII guards, retrieval, LLM calls, and real activity logging |
| API | `backend/app/main.py` | FastAPI endpoints, Pydantic validation, multipart PDF upload, CORS |
