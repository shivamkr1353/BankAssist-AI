"""
Text Chunker — Splits documents into smaller overlapping chunks.

Preserves the 500-character chunk size with 50-character overlap (configurable),
while tracking PDF page_number metadata when per-page content is available.
"""

from typing import Dict, List
from app.config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_document(document: Dict) -> List[Dict]:
    """
    Split a document into overlapping chunks.

    If the document contains per-page data (from a PDF), chunks are created
    per page so each chunk preserves its exact page_number.
    """
    metadata = document["metadata"]
    doc_id = metadata.get("document_id", metadata["document_name"])
    pages = document.get("pages") or []

    raw_chunks: List[Dict] = []

    if pages:
        for page in pages:
            page_num = page["page_number"]
            cleaned_page = _clean_text(page["text"])
            if not cleaned_page.strip():
                continue
            page_splits = _split_text(cleaned_page, CHUNK_SIZE, CHUNK_OVERLAP)
            for split_text in page_splits:
                raw_chunks.append({
                    "text": split_text,
                    "page_number": page_num,
                })
    else:
        cleaned_text = _clean_text(document["text"])
        if not cleaned_text.strip():
            return []
        for split_text in _split_text(cleaned_text, CHUNK_SIZE, CHUNK_OVERLAP):
            raw_chunks.append({
                "text": split_text,
                "page_number": None,
            })

    total_chunks = len(raw_chunks)
    chunks: List[Dict] = []

    for i, item in enumerate(raw_chunks):
        chunk_meta = {
            **metadata,
            "chunk_id": f"{doc_id}_chunk_{i}",
            "chunk_index": i,
            "total_chunks": total_chunks,
        }
        if item["page_number"] is not None:
            chunk_meta["page_number"] = item["page_number"]

        chunks.append({
            "text": item["text"],
            "metadata": chunk_meta,
        })

    return chunks


def chunk_documents(documents: List[Dict]) -> List[Dict]:
    """Chunk multiple documents into a flat list of chunk dicts."""
    all_chunks: List[Dict] = []
    for doc in documents:
        all_chunks.extend(chunk_document(doc))
    return all_chunks


def _clean_text(text: str) -> str:
    """Clean text by removing excessive whitespace while preserving paragraph breaks."""
    text = text.replace("\t", " ")
    lines = text.split("\n")
    cleaned_lines = []
    blank_count = 0
    for line in lines:
        stripped = line.strip()
        if not stripped:
            blank_count += 1
            if blank_count <= 1:
                cleaned_lines.append("")
        else:
            blank_count = 0
            cleaned_lines.append(stripped)
    return "\n".join(cleaned_lines)


def _split_text(text: str, chunk_size: int, chunk_overlap: int) -> List[str]:
    """Split text into chunks of ~chunk_size characters with chunk_overlap."""
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        if end >= len(text):
            tail = text[start:].strip()
            if tail:
                chunks.append(tail)
            break

        break_point = _find_break_point(text, start, end)
        chunk_text = text[start:break_point].strip()
        if chunk_text:
            chunks.append(chunk_text)

        next_start = break_point - chunk_overlap
        if next_start <= start:
            next_start = break_point
        start = next_start

    return chunks


def _find_break_point(text: str, start: int, end: int) -> int:
    """Find the best break point near 'end' (paragraph > sentence > newline > word)."""
    search_text = text[start:end]

    last_para = search_text.rfind("\n\n")
    if last_para > len(search_text) * 0.5:
        return start + last_para + 2

    last_sentence = search_text.rfind(". ")
    if last_sentence > len(search_text) * 0.5:
        return start + last_sentence + 2

    last_newline = search_text.rfind("\n")
    if last_newline > len(search_text) * 0.5:
        return start + last_newline + 1

    last_space = search_text.rfind(" ")
    if last_space > len(search_text) * 0.3:
        return start + last_space + 1

    return end
