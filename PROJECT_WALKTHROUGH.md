# Project Walkthrough — 2-Minute Interview Explanation

Use this script when an interviewer asks: *"Tell me about a project you've worked on."*

---

## The Script

> I built **BankAssist AI – Banking Intelligence & Sales Copilot**, a Retrieval-Augmented Generation (RAG) web application designed to help banking sales executives and relationship managers answer customer queries, compare financial products, handle objections ethically, and structure customer interactions.
>
> **The problem** I wanted to solve is that banking products—savings accounts, credit cards, personal loans, home loans, fixed deposits, and fee schedules—have detailed rules, charges, and eligibility disclosures spread across many brochures. Ungrounded LLMs risk hallucinating interest rates or fees, while basic keyword search misses conversational customer questions.
>
> **How it works** — the system has two main pipelines:
>
> First, the **ingestion pipeline**. It loads banking reference brochures and uploaded PDFs (extracting text page-by-page with PyMuPDF so PDF page numbers are preserved), splits them into 500-character chunks with 50-character overlap, and generates 384-dimensional embeddings using `all-MiniLM-L6-v2` from `sentence-transformers`. These chunks, vectors, and metadata are stored in a persistent ChromaDB cosine collection.
>
> Second, the **retrieval and copilot workflows**. When an executive asks a question, compares two products, handles a customer objection, or analyzes a synthetic customer scenario, the query is embedded with the same model, ChromaDB retrieves the Top-K matching chunks, and Google's Gemini API generates a strictly source-grounded response with document and page-number citations. If information is missing from the knowledge base, the assistant explicitly states so instead of inventing figures.
>
> **The tech stack** is React with Vite for the frontend, Python with FastAPI for the backend, ChromaDB for vector storage, `sentence-transformers` for embeddings, PyMuPDF for PDF processing, and the Gemini API for grounded generation.
>
> **Key design decisions**: I kept the RAG pipeline explicit without heavy wrapper frameworks so every step—ingestion, chunking, embedding, cosine search, prompt grounding, and evaluation—is transparent and auditable. I also added input guardrails to block real card/PAN identifiers in synthetic customer workflows and built an evaluation suite testing retrieval relevance, multi-document queries, missing-information refusals, and ethical disclosures.

---

## Key Points to Emphasize

1. **End-to-end RAG mastery** — Explicit ingestion, chunking, embedding, cosine search, and grounded generation.
2. **Banking & ethical sales focus** — Transparent fee disclosures, needs-first objection handling, and non-approval disclaimers on customer discovery.
3. **Practical engineering** — PDF upload with page-number citations, document deletion, Pydantic validation, and measured RAG evaluation (`evaluate.py`).
4. **Honest scope** — Portfolio project using public-style educational brochures and synthetic customer scenarios, not connected to any real bank or core banking system.
