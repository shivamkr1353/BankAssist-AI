"""
RAG Pipeline — Orchestrates document ingestion, semantic retrieval,
and Gemini-powered banking intelligence workflows for BankAssist AI.
"""

import json
import logging
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from app.config import (
    BANKING_CATEGORIES,
    DOCUMENTS_DIR,
    QUERY_HISTORY_PATH,
    REGISTRY_PATH,
    TOP_K,
    UPLOADS_DIR,
)
from app.ingestion.chunker import chunk_documents
from app.ingestion.embedder import embed_query, embed_texts
from app.ingestion.loader import load_all_documents, load_document, normalize_category
from app.llm.generator import (
    generate_answer,
    generate_customer_analysis,
    generate_interaction_summary,
    generate_objection_response,
    generate_product_comparison,
)
from app.retrieval.retriever import (
    add_documents,
    delete_document_chunks,
    get_collection_count,
    list_indexed_documents_summary,
    query_documents,
    reset_collection,
)

logger = logging.getLogger(__name__)


# --- Registry & Query History Helpers ---

def _read_json(path: Path, default):
    if not path.exists():
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def _write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _format_sources(results: List[Dict]) -> List[Dict]:
    """Convert raw ChromaDB retrieval results into clean API source citation objects."""
    sources = []
    for result in results:
        meta = result["metadata"]
        distance = result.get("distance")
        score = round(max(0.0, 1.0 - distance), 4) if distance is not None else None
        page_num = meta.get("page_number")
        sources.append({
            "document_name": meta.get("document_name", "Unknown"),
            "source": meta.get("source", meta.get("document_name", "Unknown")),
            "banking_category": meta.get("banking_category", meta.get("topic", "General")),
            "page_number": page_num if isinstance(page_num, int) and page_num > 0 else None,
            "chunk_preview": (
                result["text"][:220] + "..."
                if len(result["text"]) > 220
                else result["text"]
            ),
            "relevance_score": score,
        })
    return sources


def _record_query_history(question: str, category: Optional[str], sources_count: int) -> None:
    """Persist real user query activity (no sensitive data) for the Dashboard."""
    history = _read_json(QUERY_HISTORY_PATH, [])
    entry = {
        "question": question[:200],
        "category": category or "All Categories",
        "sources_used": sources_count,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }
    history.insert(0, entry)
    _write_json(QUERY_HISTORY_PATH, history[:15])


def validate_no_sensitive_pii(text: str) -> None:
    """
    Reject inputs containing patterns resembling real card numbers, PANs, or CVVs.
    This portfolio demo is restricted to synthetic customer scenarios.
    """
    if not text:
        return
    # 13-19 consecutive digits (or 4-4-4-4 card grouping)
    if re.search(r"\b(?:\d[ -]*?){13,19}\b", text):
        raise ValueError(
            "Input appears to contain a card or account number. "
            "Please use synthetic descriptions only — never enter real card or account numbers."
        )
    # Indian PAN pattern (5 letters, 4 digits, 1 letter)
    if re.search(r"\b[A-Z]{5}\d{4}[A-Z]\b", text):
        raise ValueError(
            "Input appears to contain a PAN number. "
            "Please remove real personal identifiers and use synthetic scenarios only."
        )


# --- Document Ingestion & Management ---

def ingest_documents() -> Dict:
    """
    Run full ingestion across default banking documents and saved uploads:
    load -> chunk -> embed -> store in ChromaDB -> update registry.
    """
    logger.info("Starting full banking knowledge base ingestion...")
    reset_collection()

    existing_registry = _read_json(REGISTRY_PATH, {})
    default_docs = load_all_documents([str(DOCUMENTS_DIR)], is_default=True)

    # Preserve custom category/source metadata for previously uploaded files
    uploaded_docs = []
    if UPLOADS_DIR.exists():
        for file_path in sorted(UPLOADS_DIR.iterdir()):
            if file_path.is_file() and file_path.suffix.lower() in {".pdf", ".md", ".txt"}:
                doc_id = f"upload_{file_path.stem.lower()}"
                prev = existing_registry.get(doc_id, {})
                try:
                    doc = load_document(
                        str(file_path),
                        banking_category=prev.get("banking_category"),
                        source=prev.get("source"),
                        upload_date=prev.get("upload_date"),
                        document_id=doc_id,
                        document_name=prev.get("document_name", file_path.name),
                        is_default=False,
                    )
                    uploaded_docs.append(doc)
                except Exception as exc:
                    logger.warning("Skipping uploaded file %s: %s", file_path.name, exc)

    documents = default_docs + uploaded_docs
    if not documents:
        _write_json(REGISTRY_PATH, {})
        return {
            "status": "warning",
            "message": "No banking documents found in data directories.",
            "documents_loaded": 0,
            "chunks_stored": 0,
        }

    chunks = chunk_documents(documents)
    texts = [chunk["text"] for chunk in chunks]
    embeddings = embed_texts(texts)
    count = add_documents(chunks, embeddings)

    # Update registry with accurate chunk counts
    chunk_counts: Dict[str, int] = {}
    for ch in chunks:
        did = ch["metadata"]["document_id"]
        chunk_counts[did] = chunk_counts.get(did, 0) + 1

    registry = {}
    for doc in documents:
        meta = doc["metadata"]
        did = meta["document_id"]
        registry[did] = {
            "id": did,
            "document_name": meta["document_name"],
            "banking_category": meta["banking_category"],
            "source": meta["source"],
            "upload_date": meta["upload_date"],
            "file_type": meta["file_type"],
            "file_path": meta["file_path"],
            "is_default": meta["is_default"],
            "page_count": meta.get("page_count"),
            "chunk_count": chunk_counts.get(did, 0),
            "status": "indexed",
        }
    _write_json(REGISTRY_PATH, registry)

    logger.info("Ingestion complete: %d documents, %d chunks.", len(documents), count)
    return {
        "status": "success",
        "message": f"Successfully indexed {len(documents)} banking documents ({count} chunks).",
        "documents_loaded": len(documents),
        "chunks_stored": count,
    }


def ingest_uploaded_file(
    file_path: Path,
    original_filename: str,
    banking_category: Optional[str] = None,
    source: Optional[str] = None,
) -> Dict:
    """Ingest a single uploaded PDF/MD/TXT file into ChromaDB and update the registry."""
    safe_stem = "".join(
        ch if ch.isalnum() or ch in ("-", "_") else "_"
        for ch in Path(original_filename).stem.lower()
    ).strip("_") or "uploaded_doc"
    doc_id = f"upload_{safe_stem}"

    resolved_category = normalize_category(banking_category, Path(original_filename).stem)
    upload_ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    resolved_source = (source or "").strip() or f"Uploaded PDF/Doc ({original_filename})"

    document = load_document(
        file_path=str(file_path),
        banking_category=resolved_category,
        source=resolved_source,
        upload_date=upload_ts,
        document_id=doc_id,
        document_name=original_filename,
        is_default=False,
    )

    chunks = chunk_documents([document])
    if not chunks:
        raise ValueError(f"Document '{original_filename}' produced zero readable text chunks.")

    # Remove previous chunks for this doc_id if overwriting
    delete_document_chunks(doc_id)

    embeddings = embed_texts([c["text"] for c in chunks])
    stored = add_documents(chunks, embeddings)

    registry = _read_json(REGISTRY_PATH, {})
    meta = document["metadata"]
    registry[doc_id] = {
        "id": doc_id,
        "document_name": meta["document_name"],
        "banking_category": meta["banking_category"],
        "source": meta["source"],
        "upload_date": meta["upload_date"],
        "file_type": meta["file_type"],
        "file_path": str(file_path),
        "is_default": False,
        "page_count": meta.get("page_count"),
        "chunk_count": stored,
        "status": "indexed",
    }
    _write_json(REGISTRY_PATH, registry)

    return {
        "status": "success",
        "message": f"Uploaded and indexed '{original_filename}' ({stored} chunks).",
        "documents_loaded": 1,
        "chunks_stored": stored,
        "document": registry[doc_id],
    }


def list_documents() -> Dict:
    """Return all indexed documents and category summary, synced with ChromaDB."""
    chroma_docs = list_indexed_documents_summary()
    registry = _read_json(REGISTRY_PATH, {})

    documents = []
    for doc_id, chroma_info in chroma_docs.items():
        reg_info = registry.get(doc_id, {})
        documents.append({
            "id": doc_id,
            "document_name": reg_info.get("document_name", chroma_info["document_name"]),
            "banking_category": reg_info.get("banking_category", chroma_info["banking_category"]),
            "source": reg_info.get("source", chroma_info["source"]),
            "upload_date": reg_info.get("upload_date", chroma_info["upload_date"]),
            "file_type": reg_info.get("file_type", chroma_info["file_type"]),
            "is_default": reg_info.get("is_default", chroma_info["is_default"]),
            "page_count": reg_info.get("page_count"),
            "chunk_count": chroma_info["chunk_count"],
            "status": "indexed",
        })

    # Sort: uploaded docs newest first, then default docs alphabetically
    documents.sort(key=lambda d: (d["is_default"], d["document_name"]))
    active_categories = sorted({d["banking_category"] for d in documents})

    return {
        "documents": documents,
        "total_documents": len(documents),
        "total_chunks": sum(d["chunk_count"] for d in documents),
        "categories": BANKING_CATEGORIES,
        "active_categories": active_categories,
    }


def delete_document(document_id: str) -> Dict:
    """Safely delete a document from ChromaDB, registry, and uploads directory (if uploaded)."""
    deleted_chunks = delete_document_chunks(document_id)
    registry = _read_json(REGISTRY_PATH, {})
    doc_entry = registry.pop(document_id, None)

    if deleted_chunks == 0 and doc_entry is None:
        raise KeyError(f"Document '{document_id}' not found.")

    _write_json(REGISTRY_PATH, registry)

    # Remove uploaded file from disk only if it's inside UPLOADS_DIR
    if doc_entry and not doc_entry.get("is_default", True) and doc_entry.get("file_path"):
        try:
            target = Path(doc_entry["file_path"]).resolve()
            uploads_root = UPLOADS_DIR.resolve()
            if uploads_root in target.parents and target.exists():
                target.unlink()
        except Exception as exc:
            logger.warning("Failed to remove uploaded file for %s: %s", document_id, exc)

    return {
        "status": "success",
        "message": f"Deleted document '{document_id}' ({deleted_chunks} chunks removed).",
        "deleted_chunks": deleted_chunks,
    }


# --- Conversational Banking RAG ---

def ask_question(
    question: str,
    category: Optional[str] = None,
    history: Optional[List[Dict]] = None,
) -> Dict:
    """Run the RAG question-answering pipeline with optional category filtering."""
    if not question or not question.strip():
        return {"answer": "Please enter a banking question.", "sources": [], "retrieved_count": 0}

    if get_collection_count() == 0:
        return {
            "answer": "The banking knowledge base is currently empty. Please upload documents or run Knowledge Base Sync first.",
            "sources": [],
            "retrieved_count": 0,
        }

    where_filter = None
    if category and category != "All" and category in BANKING_CATEGORIES:
        where_filter = {"banking_category": category}

    question_embedding = embed_query(question)
    results = query_documents(question_embedding, top_k=TOP_K, where=where_filter)

    if not results:
        return {
            "answer": (
                "The knowledge base does not contain sufficient information for this query"
                + (f" under '{category}'." if where_filter else ".")
            ),
            "sources": [],
            "retrieved_count": 0,
        }

    answer = generate_answer(question, results, history=history)
    sources = _format_sources(results)
    _record_query_history(question.strip(), category, len(sources))

    return {
        "answer": answer,
        "sources": sources,
        "retrieved_count": len(sources),
    }


# --- Product Comparison ---

def compare_products(product_a: str, product_b: str) -> Dict:
    """Retrieve dedicated context for two banking products and generate a structured comparison."""
    if get_collection_count() == 0:
        raise ValueError("Knowledge base is empty. Please ingest banking documents first.")

    def _retrieve_for_product(product_label: str) -> List[Dict]:
        query = f"{product_label} features eligibility minimum balance fees charges interest rates documentation conditions"
        emb = embed_query(query)
        matched_category = next(
            (cat for cat in BANKING_CATEGORIES if cat.lower() == product_label.strip().lower()),
            None,
        )
        where = {"banking_category": matched_category} if matched_category else None
        chunks = query_documents(emb, top_k=5, where=where)
        if not chunks and where:
            chunks = query_documents(emb, top_k=5)
        return chunks

    chunks_a = _retrieve_for_product(product_a)
    chunks_b = _retrieve_for_product(product_b)

    comparison = generate_product_comparison(product_a, product_b, chunks_a, chunks_b)
    comparison["sources_a"] = _format_sources(chunks_a)
    comparison["sources_b"] = _format_sources(chunks_b)
    return comparison


# --- Sales Objection Handler ---

def handle_sales_objection(objection: str, product_context: Optional[str] = None) -> Dict:
    """Retrieve product evidence and generate an ethical sales objection response."""
    if get_collection_count() == 0:
        raise ValueError("Knowledge base is empty. Please ingest banking documents first.")

    search_text = f"{product_context} {objection}" if product_context else objection
    emb = embed_query(search_text)

    where = None
    if product_context and product_context in BANKING_CATEGORIES:
        where = {"banking_category": product_context}

    chunks = query_documents(emb, top_k=4, where=where)

    # Also include general ethical/charges context if filtered results are sparse
    if len(chunks) < 3:
        general_chunks = query_documents(emb, top_k=4)
        seen_texts = {c["text"] for c in chunks}
        for gc in general_chunks:
            if gc["text"] not in seen_texts:
                chunks.append(gc)
                seen_texts.add(gc["text"])

    result = generate_objection_response(objection, product_context, chunks[:5])
    result["sources"] = _format_sources(chunks[:5])
    return result


# --- Customer Requirement Analyzer ---

def analyze_customer_requirements(profile: Dict) -> Dict:
    """Analyze a synthetic customer scenario and suggest relevant product categories."""
    for field in ("customer_type", "monthly_income", "requirement", "existing_relationship", "priority", "additional_notes"):
        validate_no_sensitive_pii(str(profile.get(field) or ""))

    if get_collection_count() == 0:
        raise ValueError("Knowledge base is empty. Please ingest banking documents first.")

    search_query = (
        f"Customer {profile.get('customer_type')} looking for {profile.get('requirement')} "
        f"with priority {profile.get('priority')} relationship {profile.get('existing_relationship')}"
    )
    emb = embed_query(search_query)
    chunks = query_documents(emb, top_k=7)

    analysis = generate_customer_analysis(profile, chunks)
    analysis["sources"] = _format_sources(chunks)
    return analysis


# --- Customer Interaction Summarizer ---

def summarize_customer_interaction(notes: str) -> Dict:
    """Generate a structured, copy-ready summary from sales executive interaction notes."""
    validate_no_sensitive_pii(notes)

    chunks: List[Dict] = []
    if get_collection_count() > 0:
        emb = embed_query(notes)
        chunks = query_documents(emb, top_k=3)

    summary = generate_interaction_summary(notes, chunks)

    products = ", ".join(summary.get("products_discussed") or []) or "Not specified"
    concerns = "\n- ".join(summary.get("customer_concerns") or ["None noted"])
    pending = "\n- ".join(summary.get("pending_questions") or ["None noted"])
    next_steps = "\n- ".join(summary.get("suggested_next_steps") or ["None noted"])

    formatted_text = (
        f"CUSTOMER INTERACTION SUMMARY\n"
        f"============================\n"
        f"Customer Requirement:\n{summary.get('customer_requirement', '')}\n\n"
        f"Products Discussed:\n{products}\n\n"
        f"Customer Concerns:\n- {concerns}\n\n"
        f"Information Provided:\n{summary.get('information_provided', '')}\n\n"
        f"Pending Questions:\n- {pending}\n\n"
        f"Suggested Next Steps:\n- {next_steps}\n\n"
        f"Follow-up Action:\n{summary.get('follow_up_action', '')}"
    )

    summary["formatted_text"] = formatted_text
    return summary


# --- Dashboard Summary ---

def get_dashboard_summary() -> Dict:
    """Return real, non-fabricated dashboard metrics from ChromaDB, registry, and query history."""
    docs_info = list_documents()
    documents = docs_info["documents"]
    recent_uploads = sorted(
        documents,
        key=lambda d: d.get("upload_date", ""),
        reverse=True,
    )[:5]

    recent_queries = _read_json(QUERY_HISTORY_PATH, [])[:6]

    category_counts: Dict[str, int] = {}
    for doc in documents:
        cat = doc["banking_category"]
        category_counts[cat] = category_counts.get(cat, 0) + 1

    return {
        "total_documents": docs_info["total_documents"],
        "total_chunks": docs_info["total_chunks"],
        "available_categories": BANKING_CATEGORIES,
        "active_categories_count": len(docs_info["active_categories"]),
        "category_breakdown": category_counts,
        "recent_uploads": recent_uploads,
        "recent_queries": recent_queries,
    }
