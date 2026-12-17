import { useCallback, useEffect, useState } from "react";
import {
  deleteDocument,
  getDocuments,
  syncKnowledgeBase,
  uploadDocument,
} from "../services/api";

const BANKING_CATEGORIES = [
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
];

export default function KnowledgeBasePage({ onDocumentsUpdated }) {
  const [docsData, setDocsData] = useState({ documents: [], total_documents: 0, total_chunks: 0 });
  const [loading, setLoading] = useState(true);
  const [selectedFile, setSelectedFile] = useState(null);
  const [category, setCategory] = useState("Savings Accounts");
  const [sourceLabel, setSourceLabel] = useState("");
  const [uploading, setUploading] = useState(false);
  const [syncing, setSyncing] = useState(false);
  const [deletingId, setDeletingId] = useState(null);
  const [statusMessage, setStatusMessage] = useState(null);
  const [error, setError] = useState(null);

  const fetchDocs = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getDocuments();
      setDocsData(data);
    } catch (err) {
      setError(err.message || "Failed to load documents.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDocs();
  }, [fetchDocs]);

  async function handleUpload(e) {
    e.preventDefault();
    if (!selectedFile) return;

    setUploading(true);
    setError(null);
    setStatusMessage(null);
    try {
      const res = await uploadDocument(selectedFile, category, sourceLabel);
      setStatusMessage(res.message);
      setSelectedFile(null);
      setSourceLabel("");
      const fileInput = document.getElementById("kb-file-input");
      if (fileInput) fileInput.value = "";
      await fetchDocs();
      if (onDocumentsUpdated) onDocumentsUpdated();
    } catch (err) {
      setError(err.message || "Document upload failed.");
    } finally {
      setUploading(false);
    }
  }

  async function handleSync() {
    setSyncing(true);
    setError(null);
    setStatusMessage(null);
    try {
      const res = await syncKnowledgeBase();
      setStatusMessage(res.message);
      await fetchDocs();
      if (onDocumentsUpdated) onDocumentsUpdated();
    } catch (err) {
      setError(err.message || "Knowledge base sync failed.");
    } finally {
      setSyncing(false);
    }
  }

  async function handleDelete(doc) {
    const confirmed = window.confirm(
      `Remove "${doc.document_name}" and its ${doc.chunk_count} indexed chunks from the knowledge base?`
    );
    if (!confirmed) return;

    setDeletingId(doc.id);
    setError(null);
    setStatusMessage(null);
    try {
      const res = await deleteDocument(doc.id);
      setStatusMessage(res.message);
      await fetchDocs();
      if (onDocumentsUpdated) onDocumentsUpdated();
    } catch (err) {
      setError(err.message || "Failed to delete document.");
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <div className="page-container">
      <div className="page-header-row">
        <div>
          <h2 className="page-title">Banking Knowledge Base</h2>
          <p className="page-subtitle">
            Upload official public banking PDF brochures, assign categories, and manage indexed vector chunks.
          </p>
        </div>
        <button className="btn-secondary" onClick={handleSync} disabled={syncing || uploading}>
          {syncing ? "Re-indexing..." : "Re-sync Default Knowledge Base"}
        </button>
      </div>

      {statusMessage && <div className="alert alert-success">{statusMessage}</div>}
      {error && <div className="alert alert-error">{error}</div>}

      <form className="card section-card" onSubmit={handleUpload}>
        <h3 className="card-title">Upload &amp; Ingest Banking Document</h3>
        <p className="muted-caption" style={{ marginBottom: "14px" }}>
          Supports PDF (with automatic page-number tracking), Markdown (.md), and Text (.txt) files. Chunks are embedded with all-MiniLM-L6-v2 and stored in ChromaDB.
        </p>

        <div className="form-three-col">
          <div className="field-group">
            <label className="field-label" htmlFor="kb-file-input">Document File (.pdf, .md, .txt)</label>
            <input
              id="kb-file-input"
              type="file"
              accept=".pdf,.md,.txt"
              className="file-input"
              onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
              required
            />
          </div>

          <div className="field-group">
            <label className="field-label">Banking Category</label>
            <select
              className="select-input full-width"
              value={category}
              onChange={(e) => setCategory(e.target.value)}
            >
              {BANKING_CATEGORIES.map((cat) => (
                <option key={cat} value={cat}>
                  {cat}
                </option>
              ))}
            </select>
          </div>

          <div className="field-group">
            <label className="field-label">Source Label (Optional)</label>
            <input
              type="text"
              className="text-input"
              value={sourceLabel}
              onChange={(e) => setSourceLabel(e.target.value)}
              placeholder="e.g., Public Product Brochure 2026"
            />
          </div>
        </div>

        <div style={{ marginTop: "16px", display: "flex", justifyContent: "flex-end" }}>
          <button type="submit" className="btn-primary" disabled={uploading || !selectedFile}>
            {uploading ? "Extracting & Indexing..." : "Upload & Index Document"}
          </button>
        </div>
      </form>

      <div className="card section-card">
        <div className="card-header-row">
          <h3 className="card-title">
            Indexed Documents ({docsData.total_documents})
          </h3>
          <span className="badge badge-navy">{docsData.total_chunks} total chunks</span>
        </div>

        {loading ? (
          <div className="loading-inline">
            <span className="spinner-navy"></span>
            <span>Loading knowledge base inventory...</span>
          </div>
        ) : docsData.documents.length === 0 ? (
          <div className="empty-state">
            No documents currently indexed. Upload a PDF above or click &ldquo;Re-sync Default Knowledge Base&rdquo;.
          </div>
        ) : (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Document Name</th>
                  <th>Banking Category</th>
                  <th>Source</th>
                  <th>Upload Date</th>
                  <th>Chunks</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {docsData.documents.map((doc) => (
                  <tr key={doc.id}>
                    <td>
                      <div className="doc-name-cell">{doc.document_name}</div>
                      <div className="doc-type-sub">
                        {doc.file_type || "DOC"}
                        {doc.page_count ? ` · ${doc.page_count} pages` : ""}
                      </div>
                    </td>
                    <td>
                      <span className="badge badge-navy">{doc.banking_category}</span>
                    </td>
                    <td className="source-cell">{doc.source}</td>
                    <td className="date-cell">{doc.upload_date || "—"}</td>
                    <td>{doc.chunk_count}</td>
                    <td>
                      <span className="status-pill-ok">Indexed</span>
                    </td>
                    <td>
                      <button
                        type="button"
                        className="btn-danger-sm"
                        onClick={() => handleDelete(doc)}
                        disabled={deletingId === doc.id}
                      >
                        {deletingId === doc.id ? "Removing..." : "Delete"}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
