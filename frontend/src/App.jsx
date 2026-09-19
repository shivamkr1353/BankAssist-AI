import { useState, useEffect } from "react";
import QuestionInput from "./components/QuestionInput";
import AnswerDisplay from "./components/AnswerDisplay";
import SourcesList from "./components/SourcesList";
import { askQuestion, checkHealth, triggerIngest } from "./services/api";
import "./index.css";

export default function App() {
  const [answer, setAnswer] = useState(null);
  const [sources, setSources] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [backendStatus, setBackendStatus] = useState("checking");
  const [docCount, setDocCount] = useState(0);
  const [isIngesting, setIsIngesting] = useState(false);

  // Check backend health on mount
  useEffect(() => {
    checkHealth()
      .then((data) => {
        setBackendStatus("connected");
        setDocCount(data.collection_count);
      })
      .catch(() => setBackendStatus("disconnected"));
  }, []);

  async function handleAsk(question) {
    setIsLoading(true);
    setError(null);
    setAnswer(null);
    setSources([]);

    try {
      const result = await askQuestion(question);
      setAnswer(result.answer);
      setSources(result.sources);
    } catch (err) {
      setError(err.message || "Something went wrong. Please try again.");
    } finally {
      setIsLoading(false);
    }
  }

  async function handleIngest() {
    setIsIngesting(true);
    setError(null);
    try {
      const result = await triggerIngest();
      setDocCount(result.chunks_stored);
      alert(`Ingestion complete! Loaded ${result.documents_loaded} documents, created ${result.chunks_stored} chunks.`);
    } catch (err) {
      setError("Ingestion failed: " + (err.message || "Unknown error"));
    } finally {
      setIsIngesting(false);
    }
  }

  return (
    <div className="app">
      <header className="header">
        <div className="header-content">
          <div className="header-left">
            <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
              <img src="/favicon.svg" alt="SAP Navigator Logo" style={{ width: "32px", height: "32px", borderRadius: "8px" }} />
              <h1 className="title">SAP Intelligence & Knowledge Navigator</h1>
            </div>
            <p className="subtitle">RAG-powered SAP knowledge and troubleshooting assistant</p>
          </div>
          <div className="header-right">
            <div className={`status-dot ${backendStatus}`}></div>
            <span className="status-text">
              {backendStatus === "connected"
                ? `Backend connected · ${docCount} chunks`
                : backendStatus === "checking"
                ? "Checking..."
                : "Backend offline"}
            </span>
            <button
              className="ingest-btn"
              onClick={handleIngest}
              disabled={isIngesting || backendStatus !== "connected"}
            >
              {isIngesting ? "Ingesting..." : "Ingest Documents"}
            </button>
          </div>
        </div>
      </header>

      <main className="main">
        <QuestionInput onAsk={handleAsk} isLoading={isLoading} />

        {error && (
          <div className="error-banner">
            <span className="error-icon">⚠</span>
            <p>{error}</p>
          </div>
        )}

        <AnswerDisplay answer={answer} isLoading={isLoading} />
        <SourcesList sources={sources} />
      </main>

      <footer className="footer">
        <p>
          Portfolio project demonstrating Retrieval-Augmented Generation (RAG) with SAP domain knowledge.
          <br />
          Built with React, FastAPI, ChromaDB, and Gemini API. All incident data is synthetic.
        </p>
        <p style={{ marginTop: "8px", fontWeight: 500, color: "var(--text-secondary)" }}>
          Made with <span style={{ color: "#ef4444" }}>❤️</span> by Shivam
        </p>
      </footer>
    </div>
  );
}
