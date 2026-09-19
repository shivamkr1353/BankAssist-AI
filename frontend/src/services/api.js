/**
 * API Service — Handles all communication with the FastAPI backend.
 */

const API_BASE = "http://localhost:8000";

/**
 * Ask a question to the RAG pipeline.
 * @param {string} question - The SAP-related question.
 * @returns {Promise<{answer: string, sources: Array}>}
 */
export async function askQuestion(question) {
  const response = await fetch(`${API_BASE}/api/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || `Request failed with status ${response.status}`);
  }

  return response.json();
}

/**
 * Trigger document ingestion.
 * @returns {Promise<{status: string, message: string, documents_loaded: number, chunks_stored: number}>}
 */
export async function triggerIngest() {
  const response = await fetch(`${API_BASE}/api/ingest`, {
    method: "POST",
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || `Ingestion failed with status ${response.status}`);
  }

  return response.json();
}

/**
 * Check backend health.
 * @returns {Promise<{status: string, collection_count: number}>}
 */
export async function checkHealth() {
  const response = await fetch(`${API_BASE}/api/health`);

  if (!response.ok) {
    throw new Error("Backend is not reachable");
  }

  return response.json();
}
