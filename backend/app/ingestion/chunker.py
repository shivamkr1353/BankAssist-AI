"""
Text Chunker — Splits documents into smaller overlapping chunks.

Uses character-based splitting with awareness of paragraph boundaries.
Chunk size and overlap are configurable via config.py.
"""

from typing import List, Dict
from app.config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_document(document: Dict) -> List[Dict]:
    """
    Split a document into overlapping chunks.
    
    Each chunk inherits the document's metadata and gets a unique chunk_id.
    
    Args:
        document: Dict with 'text' and 'metadata' keys.
    
    Returns:
        List of chunk dicts, each with 'text' and 'metadata'.
    """
    text = document["text"]
    metadata = document["metadata"]
    
    # Clean the text first
    text = _clean_text(text)
    
    if not text.strip():
        return []
    
    # Split into chunks
    chunks_text = _split_text(text, CHUNK_SIZE, CHUNK_OVERLAP)
    
    # Build chunk objects with metadata
    chunks = []
    for i, chunk_text in enumerate(chunks_text):
        chunk = {
            "text": chunk_text,
            "metadata": {
                **metadata,
                "chunk_id": f"{metadata['document_name']}_chunk_{i}",
                "chunk_index": i,
                "total_chunks": len(chunks_text),
            }
        }
        chunks.append(chunk)
    
    return chunks


def chunk_documents(documents: List[Dict]) -> List[Dict]:
    """
    Chunk multiple documents.
    
    Args:
        documents: List of document dicts.
    
    Returns:
        List of all chunks from all documents.
    """
    all_chunks = []
    for doc in documents:
        chunks = chunk_document(doc)
        all_chunks.extend(chunks)
    return all_chunks


def _clean_text(text: str) -> str:
    """
    Clean text by removing excessive whitespace while preserving structure.
    """
    # Replace tabs with spaces
    text = text.replace("\t", " ")
    
    # Remove excessive blank lines (keep max 2 newlines = 1 blank line)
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
    """
    Split text into chunks of approximately chunk_size characters
    with chunk_overlap characters of overlap.
    
    Tries to break at paragraph or sentence boundaries when possible.
    """
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        # Determine the end of this chunk
        end = start + chunk_size
        
        if end >= len(text):
            # Last chunk — take everything remaining
            chunks.append(text[start:].strip())
            break
        
        # Try to find a good break point (paragraph or sentence boundary)
        break_point = _find_break_point(text, start, end)
        
        chunk_text = text[start:break_point].strip()
        if chunk_text:
            chunks.append(chunk_text)
        
        # Move start forward, accounting for overlap
        start = break_point - chunk_overlap
        if start <= (break_point - chunk_size):
            # Safety: avoid going backwards too far
            start = break_point
    
    return chunks


def _find_break_point(text: str, start: int, end: int) -> int:
    """
    Find the best break point near 'end' position.
    Prefers paragraph breaks > sentence breaks > word breaks.
    """
    # Look backwards from end for a good break point
    search_text = text[start:end]
    
    # Try paragraph break (double newline)
    last_para = search_text.rfind("\n\n")
    if last_para > len(search_text) * 0.5:  # Only if it's past the halfway point
        return start + last_para + 2
    
    # Try sentence break (period + space or newline)
    last_sentence = search_text.rfind(". ")
    if last_sentence > len(search_text) * 0.5:
        return start + last_sentence + 2
    
    # Try newline break
    last_newline = search_text.rfind("\n")
    if last_newline > len(search_text) * 0.5:
        return start + last_newline + 1
    
    # Try word break (space)
    last_space = search_text.rfind(" ")
    if last_space > len(search_text) * 0.3:
        return start + last_space + 1
    
    # No good break point found — just break at chunk_size
    return end
