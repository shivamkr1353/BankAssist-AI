"""
Configuration module for the SAP Intelligence & Knowledge Navigator.

All settings are loaded from environment variables (.env file).
This keeps secrets out of the code and makes the app configurable.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- Path Configuration ---
# Base directory is the backend/ folder
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DOCUMENTS_DIR = DATA_DIR / "documents"
INCIDENTS_DIR = DATA_DIR / "incidents"
CHROMA_DIR = os.getenv("CHROMA_PATH", str(BASE_DIR / "chroma_db"))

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
COLLECTION_NAME = "sap_knowledge"
