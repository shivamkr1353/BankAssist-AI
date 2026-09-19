# Architecture — SAP Intelligence & Knowledge Navigator

## System Architecture

This document describes the technical architecture of the SAP Intelligence & Knowledge Navigator.

## High-Level Architecture

```mermaid
graph TB
    User["👤 User"] -->|Question| Frontend["React Frontend<br>(Vite, port 5173)"]
    Frontend -->|POST /api/query| Backend["FastAPI Backend<br>(Uvicorn, port 8000)"]
    Backend --> Embedder["Embedder<br>sentence-transformers<br>all-MiniLM-L6-v2"]
    Embedder -->|Query Vector| ChromaDB["ChromaDB<br>Vector Store"]
    ChromaDB -->|Top-K Chunks| Pipeline["RAG Pipeline"]
    Pipeline -->|Context + Question| LLM["Gemini API<br>gemini-3.1-flash-lite-preview"]
    LLM -->|Generated Answer| Pipeline
    Pipeline -->|Answer + Sources| Backend
    Backend -->|JSON Response| Frontend
    Frontend -->|Display| User
```

## Document Ingestion Flow

```mermaid
graph LR
    A["📄 Documents<br>(MD, TXT, PDF)"] --> B["loader.py<br>Text Extraction"]
    B --> C["chunker.py<br>Split into Chunks<br>(500 chars, 50 overlap)"]
    C --> D["embedder.py<br>Generate Vectors<br>(384 dimensions)"]
    D --> E["retriever.py<br>Store in ChromaDB"]
```

## Question Answering Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as React Frontend
    participant A as FastAPI
    participant E as Embedder
    participant C as ChromaDB
    participant G as Gemini API

    U->>F: Types question
    F->>A: POST /api/query
    A->>E: Embed question
    E-->>A: Query vector (384d)
    A->>C: Similarity search
    C-->>A: Top-5 chunks + metadata
    A->>G: Context + question prompt
    G-->>A: Generated answer
    A-->>F: JSON {answer, sources}
    F-->>U: Display answer + sources
```

## Component Responsibilities

| Component | File | Responsibility |
|-----------|------|----------------|
| Config | `config.py` | Load environment variables, define defaults |
| Loader | `ingestion/loader.py` | Read TXT, MD, PDF files; extract text and metadata |
| Chunker | `ingestion/chunker.py` | Split text into overlapping chunks; clean whitespace |
| Embedder | `ingestion/embedder.py` | Convert text to vectors using sentence-transformers |
| Retriever | `retrieval/retriever.py` | ChromaDB CRUD operations; similarity search |
| Generator | `llm/generator.py` | Build prompts; call Gemini API; return answers |
| Pipeline | `services/rag_pipeline.py` | Orchestrate ingestion and query flows |
| API | `main.py` | FastAPI endpoints; request validation; CORS |

## Data Flow Summary

**Ingestion:** Documents → Text → Chunks → Embeddings → ChromaDB  
**Query:** Question → Embedding → ChromaDB Search → Top-K Context → LLM Prompt → Answer + Sources
