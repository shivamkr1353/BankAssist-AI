# SAP Intelligence & Knowledge Navigator

> A RAG-powered SAP knowledge and troubleshooting assistant — portfolio project demonstrating Retrieval-Augmented Generation with SAP domain knowledge.

**Note:** This is an educational/portfolio project. All incident data is synthetic. This project is not connected to any real SAP production system.

---

## 1. Project Overview

This application demonstrates how **Retrieval-Augmented Generation (RAG)** can be used to search SAP-related technical and business-process knowledge and generate contextual, grounded answers.

A user asks a question like *"What is the Order-to-Cash process?"* and the system:
1. Converts the question into a vector embedding
2. Searches a ChromaDB vector database for relevant document chunks
3. Passes the retrieved context + question to a Gemini LLM
4. Returns a grounded answer with source references

## 2. Problem Statement

SAP consultants and learners need quick access to SAP knowledge across modules (SD, MM, FI), business processes (O2C, P2P), and troubleshooting guides. Traditional keyword search often fails because SAP terminology is domain-specific. This project uses **semantic search** (meaning-based retrieval) to find relevant information even when the exact keywords don't match.

## 3. Why RAG?

| Approach | Pros | Cons |
|----------|------|------|
| **Direct LLM** | Easy to use | May hallucinate, no source attribution |
| **Fine-tuning** | Domain-specific | Expensive, needs lots of data, hard to update |
| **RAG** | Grounded answers, source attribution, easy to update knowledge | Slightly more complex architecture |

RAG gives us the best of both worlds: the language understanding of an LLM combined with the accuracy of retrieving from a curated knowledge base.

## 4. Architecture

```mermaid
graph TD
    subgraph "Document Ingestion"
        A[SAP Documents] --> B[Document Loader]
        B --> C[Text Extraction]
        C --> D[Text Cleaning]
        D --> E[Chunking]
        E --> F[Embedding Model<br>all-MiniLM-L6-v2]
        F --> G[(ChromaDB)]
    end

    subgraph "Question Answering"
        H[User Question] --> I[FastAPI]
        I --> J[Question Embedding<br>Same Model]
        J --> K[ChromaDB<br>Similarity Search]
        K --> L[Top-K Chunks]
        L --> M[Prompt Construction]
        M --> N[Gemini LLM]
        N --> O[Answer + Sources]
        O --> P[React UI]
    end
```

## 5. Technology Stack

| Component | Technology |
|-----------|------------|
| Frontend | React + Vite |
| Backend | Python + FastAPI |
| Vector Database | ChromaDB |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) |
| LLM | Google Gemini API (gemini-3.1-flash-lite-preview) |
| Document Processing | PyMuPDF (PDFs), built-in (TXT, MD) |

## 6. Folder Structure

```
sap-intelligence-navigator/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI endpoints
│   │   ├── config.py            # Configuration (env vars)
│   │   ├── ingestion/
│   │   │   ├── loader.py        # Document loading (TXT, MD, PDF)
│   │   │   ├── chunker.py       # Text chunking with overlap
│   │   │   └── embedder.py      # Sentence-transformers wrapper
│   │   ├── retrieval/
│   │   │   └── retriever.py     # ChromaDB operations
│   │   ├── llm/
│   │   │   └── generator.py     # Gemini API integration
│   │   └── services/
│   │       └── rag_pipeline.py  # Full RAG orchestration
│   ├── data/
│   │   ├── documents/           # 14 SAP knowledge documents
│   │   └── incidents/           # 5 synthetic incident reports
│   ├── evaluate.py              # Evaluation script
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Main application
│   │   ├── components/
│   │   │   ├── QuestionInput.jsx
│   │   │   ├── AnswerDisplay.jsx
│   │   │   └── SourcesList.jsx
│   │   ├── services/
│   │   │   └── api.js           # Backend API calls
│   │   └── index.css            # Styles
│   └── package.json
├── .gitignore
├── README.md
├── architecture.md
├── INTERVIEW_GUIDE.md
└── PROJECT_WALKTHROUGH.md
```

## 7. Installation

### Prerequisites
- Python 3.10+ (3.11 or 3.12 recommended)
- Node.js 18+
- A Google Gemini API key ([get one here](https://aistudio.google.com/app/apikey))

### Backend Setup

```bash
cd backend

# Create and activate virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
copy .env.example .env       # Windows
# cp .env.example .env       # macOS/Linux

# Edit .env and add your Gemini API key
```

### Frontend Setup

```bash
cd frontend
npm install
```

## 8. Environment Variables

Edit `backend/.env`:

```env
GEMINI_API_KEY=your_actual_api_key_here
GEMINI_MODEL=gemini-3.1-flash-lite-preview
LLM_PROVIDER=gemini
EMBEDDING_MODEL=all-MiniLM-L6-v2
CHROMA_PATH=./chroma_db
CHUNK_SIZE=500
CHUNK_OVERLAP=50
TOP_K=5
```

**Never commit the `.env` file.** It contains your API key.

## 9. How to Add Documents

Place documents in `backend/data/documents/` or `backend/data/incidents/`:
- Supported formats: `.txt`, `.md`, `.pdf`
- Then trigger ingestion via the API or UI button

## 10. How Ingestion Works

1. **Loader** scans the data directories and reads each file.
2. **Chunker** splits each document into ~500-character chunks with 50-character overlap.
3. **Embedder** converts each chunk into a 384-dimensional vector using all-MiniLM-L6-v2.
4. **Retriever** stores the chunk text, embedding, and metadata in ChromaDB.

## 11. How Embeddings Work

An embedding is a dense vector representation of text that captures its semantic meaning. Similar texts produce vectors that are close together in the embedding space.

- Model: `all-MiniLM-L6-v2` (384 dimensions, fast, good quality)
- The SAME model is used for both document chunks and user queries
- This ensures both are in the same vector space for comparison

## 12. How ChromaDB Works

ChromaDB is a vector database that stores:
- The chunk text
- Its embedding vector
- Metadata (source file, topic, type)

When queried, it uses cosine distance to find the most similar vectors to the query vector.

## 13. How Retrieval Works

1. User's question is embedded using the same model
2. ChromaDB compares the query vector against all stored vectors
3. Returns the Top-K most similar chunks (default K=5)
4. Each result includes the distance score (lower = more similar)

## 14. How the LLM Receives Context

The prompt sent to Gemini looks like:

```
You are an SAP knowledge assistant...

CONTEXT:
--- Source 1: 08_order_to_cash.md (Topic: Order-to-Cash) ---
[retrieved chunk text]

--- Source 2: 05_sap_sd.md (Topic: SAP SD) ---
[retrieved chunk text]

QUESTION: What is the Order-to-Cash process?

ANSWER:
```

The LLM is instructed to answer ONLY from the provided context.

## 15. How to Run Backend

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

First, ingest documents:
```bash
curl -X POST http://localhost:8000/api/ingest
```

Then query:
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is SAP S/4HANA?"}'
```

## 16. How to Run Frontend

```bash
cd frontend
npm run dev
```

Open http://localhost:5173 in your browser.

## 17. Example Questions

1. What is SAP S/4HANA?
2. What is Order-to-Cash?
3. What are the main steps in the O2C process?
4. What is SAP SD?
5. What is SAP MM?
6. Why might a sales order fail?
7. What is customer master data?
8. What is the difference between SAP SD and SAP MM?
9. What is Procure-to-Pay?
10. What is SAP FI?

## 18. Limitations

- **Small knowledge base** — Only 14 documents + 5 incidents. A production system would have thousands.
- **No real SAP data** — All data is synthetic and educational.
- **No authentication** — The API is open. A production system would need auth.
- **Single user** — No concurrent user handling optimization.
- **No document upload UI** — Documents must be placed in the data directory manually.
- **No conversation memory** — Each question is independent; no follow-up context.

## 19. Future Improvements

- Add document upload through the UI
- Implement conversation history for follow-up questions
- Add more SAP modules (PP, QM, PM, WM)
- Support more document formats (DOCX, HTML)
- Add user authentication
- Implement hybrid search (keyword + semantic)
- Add re-ranking for better retrieval quality
- Deploy to cloud (AWS, GCP, Azure)
- Add monitoring and logging
- Implement feedback loop for answer quality improvement
