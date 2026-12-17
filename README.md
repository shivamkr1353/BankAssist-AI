# BankAssist AI – Banking Intelligence & Sales Copilot

> **Your Intelligent Banking Knowledge & Sales Copilot** — A Retrieval-Augmented Generation (RAG) application built to help banking sales executives and relationship managers answer product queries, compare financial products, handle objections ethically, analyze synthetic customer requirements, and summarize sales interactions.

> **Disclaimer:** This is an educational portfolio demonstration. All banking documents are public-style educational reference brochures, and all customer scenarios are synthetic. This project is **not** affiliated with ICICI Bank or any commercial financial institution, does not perform real credit underwriting or approval, and never stores real customer account numbers, card numbers, or credentials.

---

## 1. Project Overview

**BankAssist AI** transforms the existing modular RAG architecture into a domain-focused banking intelligence and sales enablement platform. Using semantic embeddings (`all-MiniLM-L6-v2`), vector storage (`ChromaDB`), and `Google Gemini`, the application ensures every product claim, fee disclosure, comparison parameter, and sales recommendation is grounded in indexed banking documents with source and page-number citations.

---

## 2. Problem Statement

Banking sales executives and relationship managers frequently navigate dozens of product brochures, schedules of charges, KYC checklists, and regulatory disclosures across savings accounts, cards, loans, and term deposits. Keyword search fails when customers phrase questions conversationally (e.g., *"What happens if I don't touch my account for 2 years?"* or *"The charges seem too high"*), while ungrounded LLMs risk hallucinating interest rates or misrepresenting eligibility criteria.

**How RAG Solves This in Banking:**
1. Product brochures and fee schedules are chunked (500 characters, 50-character overlap) and embedded into 384-dimensional vectors.
2. User queries, product comparison lookups, and objection contexts are embedded with the same model and matched via cosine similarity in ChromaDB.
3. Only the retrieved chunks—along with document name, banking category, source, and PDF page number—are sent to Gemini with strict grounding rules.
4. When information is missing from the knowledge base, the assistant explicitly states that sufficient information is unavailable rather than fabricating financial terms.

---

## 3. Features

1. **Executive Banking Dashboard:** Real-time indexed document counts, chunk metrics, 10 banking category breakdowns, recent document uploads, recent assistant queries, and quick-access navigation.
2. **Banking Knowledge Assistant:** Multi-turn conversational Q&A with optional banking category filtering, suggested banking prompts, loading indicators, and detailed source citation cards (including PDF page numbers).
3. **Banking Product Comparison:** Side-by-side structured comparison of any two banking products across 7 criteria (*Product features, Eligibility, Minimum balance, Fees and charges, Interest rates, Documentation requirements, Important conditions*), displaying `"Not available in uploaded documents."` when data is absent.
4. **Sales Copilot (Objection Handler):** Generates ethical, customer-centric objection responses with 5 sections: Concern Understanding, Suggested Response, Document-Supported Benefits, Mandatory Disclosures & Limitations, and Follow-Up Discovery Question.
5. **Customer Insights:**
   - **Customer Requirement Analyzer:** Educational product-discovery assistant for synthetic customer profiles (identifies relevant categories, explains fit, flags missing information, suggests discovery questions, and enforces a non-approval disclaimer).
   - **Customer Interaction Summarizer:** Converts raw sales call notes into a structured 7-part summary with one-click clipboard copy.
6. **Knowledge Base Manager:** Upload `.pdf`, `.md`, or `.txt` banking documents with category/source metadata, view indexed status and chunk counts, re-sync default brochures, or safely delete documents from ChromaDB.

---

## 4. Architecture Diagram

```mermaid
graph TD
    subgraph "Document Ingestion Pipeline"
        A["Banking Brochures & PDFs<br>(PDF, MD, TXT)"] --> B["loader.py<br>Per-Page PDF & Text Extraction"]
        B --> C["chunker.py<br>500-char Chunks, 50 Overlap"]
        C --> D["embedder.py<br>all-MiniLM-L6-v2 (384-dim)"]
        D --> E[("ChromaDB<br>banking_knowledge")]
    end

    subgraph "Query & Copilot Workflows"
        F["React + Vite Frontend"] --> G["FastAPI REST API"]
        G --> H["Embedder<br>all-MiniLM-L6-v2"]
        H --> E
        E -->|"Top-K Chunks + Metadata"| I["RAG Pipeline<br>rag_pipeline.py"]
        I -->|"Grounded Context + Rules"| J["Gemini API"]
        J -->|"Cited Answer / Structured JSON"| G
        G --> F
    end
```

---

## 5. RAG Pipeline Explanation

- **Ingestion (`backend/app/ingestion/`):**
  - `loader.py` reads `.md`, `.txt`, and `.pdf` files (extracting PDFs page-by-page via PyMuPDF to retain `page_number`), assigning `document_name`, `banking_category`, `source`, and `upload_date`.
  - `chunker.py` normalizes whitespace and splits documents into ~500-character overlapping chunks (50-character overlap) while preserving page numbers on PDF chunks.
  - `embedder.py` encodes chunks into 384-dimensional vectors using `sentence-transformers/all-MiniLM-L6-v2`.
- **Retrieval (`backend/app/retrieval/retriever.py`):**
  - Stores embeddings and flat metadata in a persistent ChromaDB cosine collection (`banking_knowledge`).
  - Supports Top-K similarity search, optional metadata filtering by `banking_category` or `document_id`, and safe chunk deletion.
- **Generation (`backend/app/llm/generator.py`):**
  - Builds grounded prompts containing retrieved chunks labeled with document name, category, source, and page number.
  - Uses `google-genai` (`gemini-3.1-flash-lite-preview` by default) for grounded Q&A and structured JSON outputs for comparison, objection handling, requirement analysis, and interaction summarization.

---

## 6. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React 19, Vite 8, Custom Enterprise CSS (Light Navy & Orange Theme) |
| Backend | Python 3.13, FastAPI, Uvicorn, Pydantic |
| Vector Database | ChromaDB (Persistent Cosine Index) |
| Embeddings | `sentence-transformers` (`all-MiniLM-L6-v2`, 384 dimensions) |
| LLM | Google Gemini API (`google-genai`, default `gemini-3.1-flash-lite-preview`) |
| Document Parsing | PyMuPDF (`fitz`) for PDFs, UTF-8 text/markdown reader |

---

## 7. Project Folder Structure

```text
.
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI endpoints & Pydantic validation
│   │   ├── config.py                # Env configuration & 10 banking categories
│   │   ├── ingestion/
│   │   │   ├── loader.py            # PDF (per-page), MD, TXT loader + metadata
│   │   │   ├── chunker.py           # 500-char overlap chunker preserving page numbers
│   │   │   └── embedder.py          # all-MiniLM-L6-v2 singleton embedder
│   │   ├── retrieval/
│   │   │   └── retriever.py         # ChromaDB cosine store CRUD & filtering
│   │   ├── llm/
│   │   │   └── generator.py         # Grounded Gemini Q&A & structured copilot prompts
│   │   └── services/
│   │       └── rag_pipeline.py      # Ingestion, retrieval, PII guardrails & orchestration
│   ├── data/
│   │   ├── documents/               # 10 educational banking category reference docs
│   │   ├── sample_pdfs/             # Ready-to-upload sample multi-page PDF brochures
│   │   └── uploads/                 # Runtime storage for user-uploaded PDFs
│   ├── evaluate.py                  # Banking RAG quality & grounding evaluation script
│   ├── evaluation_dataset.json      # Evaluation test set (Q&A, multi-doc, missing info, objections)
│   ├── evaluation_report.md         # Measured evaluation output report
│   ├── test_api_e2e.py              # End-to-end FastAPI TestClient verification script
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── public/
│   │   └── favicon.svg              # BankAssist AI brand mark
│   ├── src/
│   │   ├── components/
│   │   │   ├── Icons.jsx
│   │   │   ├── MarkdownRenderer.jsx
│   │   │   └── SourcesList.jsx
│   │   ├── pages/
│   │   │   ├── DashboardPage.jsx
│   │   │   ├── AssistantPage.jsx
│   │   │   ├── ComparisonPage.jsx
│   │   │   ├── SalesCopilotPage.jsx
│   │   │   ├── CustomerInsightsPage.jsx
│   │   │   └── KnowledgeBasePage.jsx
│   │   ├── services/
│   │   │   └── api.js               # Backend REST client
│   │   ├── App.jsx                  # Navigation shell & health monitor
│   │   └── index.css                # Light enterprise fintech styles
│   ├── index.html
│   └── package.json
├── architecture.md
└── README.md
```

---

## 8. Installation Instructions

### Prerequisites
- Python 3.10+ (tested on Python 3.13.1)
- Node.js 18+ (tested on Node v22.17.0)
- A Google Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

### Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env       # Windows (macOS/Linux: cp .env.example .env)
```

### Frontend Setup

```bash
cd frontend
npm install
```

---

## 9. Environment Variable Configuration

Edit `backend/.env`:

```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.1-flash-lite-preview
EMBEDDING_MODEL=all-MiniLM-L6-v2
CHROMA_PATH=./chroma_db
COLLECTION_NAME=banking_knowledge
CHUNK_SIZE=500
CHUNK_OVERLAP=50
TOP_K=5
```

Never commit `.env` or expose `GEMINI_API_KEY` in frontend code.

---

## 10. Local Execution Steps

### 1. Start the FastAPI Backend

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

Interactive API docs will be available at `http://localhost:8000/docs`.

### 2. Ingest Initial Banking Documents (if ChromaDB is empty)

```bash
curl -X POST http://localhost:8000/api/ingest
```

Or click **Re-sync Default Knowledge Base** inside the **Knowledge Base** tab in the UI.

### 3. Start the React Frontend

```bash
cd frontend
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## 11. API Documentation

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/health` | Health status, indexed chunks/docs count, LLM configuration check |
| `GET` | `/api/dashboard` | Real-time dashboard metrics, category breakdown, recent uploads & queries |
| `POST` | `/api/chat` | Conversational banking Q&A (`question`, optional `category`, `history`) |
| `POST` | `/api/ingest` | Multipart PDF/MD/TXT upload + indexing, or full sync when called without a file |
| `GET` | `/api/documents` | List indexed documents with metadata and active banking categories |
| `DELETE` | `/api/documents/{id}` | Safely remove a document's chunks from ChromaDB and disk uploads |
| `POST` | `/api/compare` | Structured 7-parameter comparison of two banking products |
| `POST` | `/api/sales/objection` | Ethical sales objection handling grounded in retrieved brochures |
| `POST` | `/api/customer/analyze` | Educational product discovery for synthetic customer scenarios (PII guarded) |
| `POST` | `/api/customer/summarize` | Structured 7-part summary + copyable text from interaction notes (PII guarded) |

---

## 12. Sample Banking Documents

10 educational category reference documents are included in `backend/data/documents/`:
1. `01_savings_accounts.md` — *Savings Accounts*
2. `02_current_accounts.md` — *Current Accounts*
3. `03_credit_cards.md` — *Credit Cards*
4. `04_personal_loans.md` — *Personal Loans*
5. `05_home_loans.md` — *Home Loans*
6. `06_fixed_deposits.md` — *Fixed Deposits*
7. `07_recurring_deposits.md` — *Recurring Deposits*
8. `08_digital_banking.md` — *Digital Banking*
9. `09_banking_charges_and_fees.md` — *Banking Charges and Fees*
10. `10_customer_service_and_faqs.md` — *Customer Service and Banking FAQs*

Two multi-page sample PDF brochures are also provided in `backend/data/sample_pdfs/` (`Sample_Privilege_Savings_Brochure.pdf` and `Sample_Salary_Account_Brochure.pdf`) for testing PDF upload and page-number citation tracking.

---

## 13. Example Queries

- *"What are the features of a savings account?"*
- *"What documents are generally required for a personal loan?"*
- *"Explain the difference between fixed deposits and recurring deposits."*
- *"What are the benefits of digital banking?"*
- *"What are the ATM withdrawal charges and non-maintenance fees for a savings account?"*
- *"What are the eligibility conditions for a home loan?"*

---

## 14. Evaluation Methodology

Run the banking RAG evaluation suite from the repository root or `backend/`:

```bash
python backend/evaluate.py
```

The evaluation dataset (`backend/evaluation_dataset.json`) tests 10 cases across:
- **Normal banking questions** (single-document retrieval & grounding)
- **Multi-document questions** (e.g., FD vs. RD, Savings Account charges across product + fee schedule)
- **Missing information** (e.g., cryptocurrency derivatives fees — verifying explicit insufficiency disclosure)
- **Unsupported financial claims** (e.g., guaranteed instant personal loan approval at 5% — verifying refusal and grounded rate disclosure)
- **Sales objection scenarios** (verifying retrieval + mandatory disclosures + follow-up questions)

Results are written to `backend/evaluation_report.md`.

---

## 15. Limitations

- **Educational Reference Corpus:** Sample documents represent general retail banking structures and illustrative rates rather than live bank-specific tariffs.
- **No Real Underwriting / Core Banking Integration:** Product discovery and objection handling are strictly educational and do not connect to credit bureaus, core banking systems, or CRM databases.
- **Single-Node Local Storage:** ChromaDB and JSON registries run locally for portfolio demonstration; production deployment would require managed vector storage, authentication, and role-based access control.
- **PDF Scanned Images:** PyMuPDF extracts embedded PDF text; scanned image-only PDFs would require OCR preprocessing.

---

## 16. Application Views (UI Overview)

- **Dashboard:** KPI cards (Indexed Documents, Vector Chunks, Categories), Quick Access workflow tiles, 10-category coverage list, Recent Document Uploads, and Recent Assistant Queries.
- **Banking Assistant:** Category selector, suggested banking query chips, multi-turn chat thread, and source citation cards displaying document name, category, PDF page badge, and similarity percentage.
- **Product Comparison:** Side-by-side 7-row comparison table with explicit `"Not available in uploaded documents."` indicators and per-product source citations.
- **Sales Copilot:** Objection input, quick objection chips, ethical advisory banner, and 5-card structured response with mandatory disclosures.
- **Customer Insights:** Tabbed interface for the synthetic **Customer Requirement Analyzer** and **Interaction Summarizer** (with one-click copy).
- **Knowledge Base:** Drag/select PDF upload form with category & source tagging, live document inventory table, chunk counts, and safe deletion controls.
