"""
Configuration module for BankAssist AI – Banking Intelligence & Sales Copilot.

All settings are loaded from environment variables (.env file).
This keeps secrets out of the code and makes the app configurable.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Base directory is the backend/ folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Explicitly load backend/.env regardless of current working directory
load_dotenv(BASE_DIR / ".env")

# --- Path Configuration ---
DATA_DIR = BASE_DIR / "data"
DOCUMENTS_DIR = DATA_DIR / "documents"
UPLOADS_DIR = DATA_DIR / "uploads"
SAMPLE_PDFS_DIR = DATA_DIR / "sample_pdfs"
REGISTRY_PATH = DATA_DIR / "documents_registry.json"
QUERY_HISTORY_PATH = DATA_DIR / "query_history.json"

_raw_chroma_path = Path(os.getenv("CHROMA_PATH", "./chroma_db"))
CHROMA_DIR = str(_raw_chroma_path if _raw_chroma_path.is_absolute() else (BASE_DIR / _raw_chroma_path).resolve())

# --- LLM Configuration ---
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini")
LLM_API_KEY = os.getenv("GEMINI_API_KEY", "")
LLM_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite-preview")

# --- Embedding Configuration ---
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# --- Chunking Configuration ---
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))

# --- Retrieval Configuration ---
TOP_K = int(os.getenv("TOP_K", "5"))

# --- ChromaDB Collection Name ---
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "banking_knowledge")

# --- Supported Banking Categories ---
BANKING_CATEGORIES = [
    "Savings Accounts",
    "Current Accounts",
    "Credit Cards",
    "Personal Loans",
    "Home Loans",
    "Fixed Deposits",
    "Recurring Deposits",
    "Digital Banking",
    "Banking Charges and Fees",
    "Customer Service and Banking FAQs",
]
