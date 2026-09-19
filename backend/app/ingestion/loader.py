"""
Document Loader — Reads files from the data directories.

Supports: .txt, .md, .pdf
Each loaded document returns its text content and metadata.
"""

import os
from pathlib import Path
from typing import List, Dict


def load_document(file_path: str) -> Dict:
    """
    Load a single document and extract its text content.
    
    Returns a dict with:
        - text: the extracted text
        - metadata: source info (filename, path, type, topic)
    """
    path = Path(file_path)
    extension = path.suffix.lower()
    
    if extension in (".txt", ".md"):
        text = _load_text_file(file_path)
    elif extension == ".pdf":
        text = _load_pdf_file(file_path)
    else:
        raise ValueError(f"Unsupported file type: {extension}")
    
    # Determine the topic from the filename
    # e.g., "05_sap_sd.md" -> "SAP SD"
    topic = _extract_topic(path.stem)
    
    # Determine document type from parent folder
    doc_type = "incident" if "incidents" in str(path) else "knowledge"
    
    return {
        "text": text,
        "metadata": {
            "source": str(path),
            "document_name": path.name,
            "topic": topic,
            "document_type": doc_type,
        }
    }


def load_all_documents(directories: List[str]) -> List[Dict]:
    """
    Scan one or more directories and load all supported documents.
    
    Args:
        directories: List of directory paths to scan.
    
    Returns:
        List of document dicts (text + metadata).
    """
    supported_extensions = {".txt", ".md", ".pdf"}
    documents = []
    
    for directory in directories:
        dir_path = Path(directory)
        if not dir_path.exists():
            print(f"Warning: Directory not found: {directory}")
            continue
        
        for file_path in sorted(dir_path.iterdir()):
            if file_path.suffix.lower() in supported_extensions:
                try:
                    doc = load_document(str(file_path))
                    documents.append(doc)
                    print(f"  Loaded: {file_path.name}")
                except Exception as e:
                    print(f"  Error loading {file_path.name}: {e}")
    
    return documents


def _load_text_file(file_path: str) -> str:
    """Read a plain text or markdown file."""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _load_pdf_file(file_path: str) -> str:
    """Extract text from a PDF using PyMuPDF."""
    try:
        import fitz  # PyMuPDF
    except ImportError:
        raise ImportError("PyMuPDF is required for PDF support. Install it: pip install pymupdf")
    
    text_parts = []
    doc = fitz.open(file_path)
    for page_num, page in enumerate(doc):
        page_text = page.get_text()
        if page_text.strip():
            text_parts.append(page_text)
    doc.close()
    
    return "\n".join(text_parts)


def _extract_topic(filename_stem: str) -> str:
    """
    Derive a human-readable topic from the filename.
    Examples:
        "01_sap_overview"  -> "SAP Overview"
        "INC-001_sales_order_failure" -> "Sales Order Failure"
    """
    # Remove leading numbers and underscores (e.g., "01_")
    name = filename_stem
    if name and name[0].isdigit():
        # Strip leading digits and underscore
        parts = name.split("_", 1)
        if len(parts) > 1:
            name = parts[1]
    
    # Handle incident IDs (e.g., "INC-001_sales_order_failure")
    if name.upper().startswith("INC-"):
        parts = name.split("_", 1)
        if len(parts) > 1:
            name = parts[1]
    
    # Convert underscores to spaces and title-case
    topic = name.replace("_", " ").title()
    
    # Fix common abbreviations that should be uppercase
    for abbr in ["Sap", "Erp", "Hana", "O2C", "P2P", "Fi", "Sd", "Mm", "S4Hana", "S4hana"]:
        topic = topic.replace(abbr, abbr.upper())
    
    # Fix specific replacements
    topic = topic.replace("S4HANA", "S/4HANA")
    
    return topic
