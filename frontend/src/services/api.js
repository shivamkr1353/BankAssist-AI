/**
 * API Service — Handles all communication with the BankAssist AI FastAPI backend.
 */

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, options);
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || `Request failed with status ${response.status}`);
  }
  return response.json();
}

export function checkHealth() {
  return request("/api/health");
}

export function getDashboard() {
  return request("/api/dashboard");
}

export function sendChatMessage(question, category = null, history = []) {
  return request("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      question,
      category: category && category !== "All" ? category : null,
      history,
    }),
  });
}

export function getDocuments() {
  return request("/api/documents");
}

export function uploadDocument(file, bankingCategory, source) {
  const formData = new FormData();
  formData.append("file", file);
  if (bankingCategory) formData.append("banking_category", bankingCategory);
  if (source) formData.append("source", source);

  return request("/api/ingest", {
    method: "POST",
    body: formData,
  });
}

export function syncKnowledgeBase() {
  return request("/api/ingest", { method: "POST" });
}

export function deleteDocument(documentId) {
  return request(`/api/documents/${encodeURIComponent(documentId)}`, {
    method: "DELETE",
  });
}

export function compareProducts(productA, productB) {
  return request("/api/compare", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ product_a: productA, product_b: productB }),
  });
}

export function analyzeObjection(objection, productContext = null) {
  return request("/api/sales/objection", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      objection,
      product_context: productContext && productContext !== "General" ? productContext : null,
    }),
  });
}

export function analyzeCustomerRequirements(profile) {
  return request("/api/customer/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(profile),
  });
}

export function summarizeInteraction(notes) {
  return request("/api/customer/summarize", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ notes }),
  });
}
