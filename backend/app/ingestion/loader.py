"""
Document Loader — Reads banking documents from data directories and uploaded files.

Supports: .txt, .md, .pdf
Preserves banking metadata including document_name, banking_category,
source, upload_date, and per-page text for PDF page_number tracking.
"""

from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from app.config import BANKING_CATEGORIES


# Mapping from filename keywords to canonical banking categories
_CATEGORY_KEYWORD_MAP = [
    ("savings", "Savings Accounts"),
    ("current", "Current Accounts"),
    ("credit_card", "Credit Cards"),
    ("credit card", "Credit Cards"),
    ("personal_loan", "Personal Loans"),
    ("personal loan", "Personal Loans"),
    ("home_loan", "Home Loans"),
    ("home loan", "Home Loans"),
    ("fixed_deposit", "Fixed Deposits"),
    ("fixed deposit", "Fixed Deposits"),
    ("recurring_deposit", "Recurring Deposits"),
    ("recurring deposit", "Recurring Deposits"),
    ("digital_banking", "Digital Banking"),
    ("digital banking", "Digital Banking"),
    ("charges", "Banking Charges and Fees"),
    ("fees", "Banking Charges and Fees"),
    ("faq", "Customer Service and Banking FAQs"),
    ("customer_service", "Customer Service and Banking FAQs"),
]


def infer_banking_category(filename_stem: str) -> str:
    """Infer a banking category from a filename stem, defaulting cleanly."""
    lowered = filename_stem.lower()
    for keyword, category in _CATEGORY_KEYWORD_MAP:
        if keyword in lowered:
            return category
    return "Customer Service and Banking FAQs"


def normalize_category(category: Optional[str], fallback_stem: str = "") -> str:
    """Return a valid banking category name."""
    if category:
        cleaned = category.strip()
        for valid in BANKING_CATEGORIES:
            if cleaned.lower() == valid.lower():
                return valid
    return infer_banking_category(fallback_stem)


def load_document(
    file_path: str,
    banking_category: Optional[str] = None,
    source: Optional[str] = None,
    upload_date: Optional[str] = None,
    document_id: Optional[str] = None,
    document_name: Optional[str] = None,
    is_default: bool = True,
) -> Dict:
    """
    Load a single document (.txt, .md, .pdf) and extract text + banking metadata.

    For PDFs, also extracts per-page entries so chunking retains exact page numbers.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Document not found: {file_path}")

    extension = path.suffix.lower()
    pages: List[Dict] = []

    if extension in (".txt", ".md"):
        text = _load_text_file(file_path)
    elif extension == ".pdf":
        pages = _load_pdf_pages(file_path)
        text = "\n\n".join(p["text"] for p in pages)
    else:
        raise ValueError(f"Unsupported file type: {extension}. Supported formats: .pdf, .md, .txt")

    if not text.strip():
        raise ValueError(f"No readable text could be extracted from '{path.name}'.")

    display_name = document_name or path.name
    category = normalize_category(banking_category, path.stem)
    doc_id = document_id or _make_document_id(path.stem)
    resolved_date = upload_date or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    resolved_source = (source or "").strip() or (
        "Public Banking Reference Brochure (Educational)"
        if is_default
        else f"Uploaded Document ({display_name})"
    )

    return {
        "text": text,
        "pages": pages,  # Non-empty for PDFs; empty for TXT/MD
        "metadata": {
            "document_id": doc_id,
            "document_name": display_name,
            "banking_category": category,
            "topic": category,
            "source": resolved_source,
            "file_path": str(path),
            "file_type": extension.lstrip(".").upper(),
            "upload_date": resolved_date,
            "document_type": "brochure" if is_default else "uploaded",
            "is_default": is_default,
            "page_count": len(pages) if pages else None,
        },
    }


def load_all_documents(directories: List[str], is_default: bool = True) -> List[Dict]:
    """
    Scan one or more directories and load all supported banking documents.
    """
    supported_extensions = {".txt", ".md", ".pdf"}
    documents: List[Dict] = []

    for directory in directories:
        dir_path = Path(directory)
        if not dir_path.exists():
            continue

        for file_path in sorted(dir_path.iterdir()):
            if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
                try:
                    doc = load_document(str(file_path), is_default=is_default)
                    documents.append(doc)
                except Exception as exc:
                    print(f"Error loading {file_path.name}: {exc}")

    return documents


def _load_text_file(file_path: str) -> str:
    """Read a plain text or markdown file."""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _load_pdf_pages(file_path: str) -> List[Dict]:
    """Extract text page-by-page from a PDF using PyMuPDF."""
    try:
        import fitz  # PyMuPDF
    except ImportError:
        raise ImportError("PyMuPDF is required for PDF support. Install it: pip install pymupdf")

    pages: List[Dict] = []
    doc = fitz.open(file_path)
    try:
        for page_index, page in enumerate(doc, start=1):
            page_text = page.get_text("text") or ""
            if page_text.strip():
                pages.append({
                    "page_number": page_index,
                    "text": page_text,
                })
    finally:
        doc.close()

    return pages


def _make_document_id(stem: str) -> str:
    """Generate a clean, deterministic document identifier from a filename stem."""
    safe = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in stem.lower())
    return safe.strip("_") or "document"
