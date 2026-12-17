import { useState } from "react";
import SourcesList from "../components/SourcesList";
import { analyzeObjection } from "../services/api";

const SAMPLE_OBJECTIONS = [
  "I already have an account with another bank.",
  "Why should I choose your credit card?",
  "The charges seem too high.",
  "I don't understand the benefits of this product.",
  "I am not interested in taking a loan.",
];

const PRODUCT_CONTEXTS = [
  "General",
  "Savings Accounts",
  "Current Accounts",
  "Credit Cards",
  "Personal Loans",
  "Home Loans",
  "Fixed Deposits",
  "Recurring Deposits",
  "Digital Banking",
];

export default function SalesCopilotPage() {
  const [objection, setObjection] = useState("");
  const [productContext, setProductContext] = useState("General");
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  async function runObjectionHandler(textToAnalyze) {
    const trimmed = textToAnalyze.trim();
    if (!trimmed || isLoading) return;

    setObjection(trimmed);
    setIsLoading(true);
    setError(null);
    try {
      const data = await analyzeObjection(trimmed, productContext);
      setResult(data);
    } catch (err) {
      setError(err.message || "Unable to generate objection response.");
    } finally {
      setIsLoading(false);
    }
  }

  function handleSubmit(e) {
    e.preventDefault();
    runObjectionHandler(objection);
  }

  return (
    <div className="page-container">
      <div className="page-header-row">
        <div>
          <h2 className="page-title">Sales Copilot — Ethical Objection Handler</h2>
          <p className="page-subtitle">
            Generate transparent, customer-centric objection responses backed by product documents and disclosures.
          </p>
        </div>
      </div>

      <div className="ethical-banner">
        <strong>Ethical Advisory Standard:</strong> Responses prioritize understanding customer needs first, never recommend high-pressure tactics, and always highlight applicable charges or limitations.
      </div>

      <form className="card section-card" onSubmit={handleSubmit}>
        <div className="form-grid">
          <div className="field-group">
            <label className="field-label">Customer Objection</label>
            <textarea
              className="textarea-input"
              rows={3}
              value={objection}
              onChange={(e) => setObjection(e.target.value)}
              placeholder='e.g., "The charges seem too high." or "Why should I choose your credit card?"'
            />
          </div>

          <div className="field-row-between">
            <div className="field-group" style={{ minWidth: "240px" }}>
              <label className="field-label">Product Context (Optional)</label>
              <select
                className="select-input full-width"
                value={productContext}
                onChange={(e) => setProductContext(e.target.value)}
              >
                {PRODUCT_CONTEXTS.map((ctx) => (
                  <option key={ctx} value={ctx}>
                    {ctx === "General" ? "Auto-detect / General Banking" : ctx}
                  </option>
                ))}
              </select>
            </div>
            <button type="submit" className="btn-primary" disabled={isLoading || !objection.trim()}>
              {isLoading ? "Generating Guidance..." : "Generate Ethical Response"}
            </button>
          </div>
        </div>

        <div className="examples-bar" style={{ marginTop: "14px", marginBottom: 0 }}>
          <span className="examples-label">Common customer objections:</span>
          <div className="chips-row">
            {SAMPLE_OBJECTIONS.map((sample) => (
              <button
                type="button"
                key={sample}
                className="chip-btn"
                onClick={() => runObjectionHandler(sample)}
                disabled={isLoading}
              >
                {sample}
              </button>
            ))}
          </div>
        </div>
      </form>

      {error && <div className="alert alert-error">{error}</div>}

      {isLoading && (
        <div className="card section-card loading-card">
          <span className="spinner-navy"></span>
          <p>Retrieving relevant banking brochures and preparing ethical response guidance...</p>
        </div>
      )}

      {!isLoading && result && (
        <div className="stack-col">
          <div className="two-col-grid">
            <div className="card section-card">
              <span className="badge badge-navy">1. Customer Concern</span>
              <h3 className="card-title" style={{ marginTop: "10px" }}>
                Understanding the Objection
              </h3>
              <p className="body-text">{result.concern_understanding}</p>
            </div>

            <div className="card section-card highlight-navy">
              <span className="badge badge-orange">2. Recommended Script</span>
              <h3 className="card-title" style={{ marginTop: "10px" }}>
                Suggested Executive Response
              </h3>
              <p className="body-text">{result.suggested_response}</p>
            </div>
          </div>

          <div className="two-col-grid">
            <div className="card section-card">
              <span className="badge badge-navy">3. Grounded Benefits</span>
              <h3 className="card-title" style={{ marginTop: "10px" }}>
                Relevant Product Benefits (From Docs)
              </h3>
              <ul className="clean-list">
                {(result.supported_benefits || []).map((b, i) => (
                  <li key={i}>{b}</li>
                ))}
              </ul>
            </div>

            <div className="card section-card disclosure-card">
              <span className="badge badge-orange">4. Mandatory Disclosures</span>
              <h3 className="card-title" style={{ marginTop: "10px" }}>
                Limitations &amp; Charges to Disclose
              </h3>
              <ul className="clean-list">
                {(result.disclosures_and_limitations || []).map((d, i) => (
                  <li key={i}>{d}</li>
                ))}
              </ul>
            </div>
          </div>

          <div className="card section-card">
            <span className="badge badge-navy">5. Needs Discovery</span>
            <h3 className="card-title" style={{ marginTop: "10px" }}>
              Suggested Follow-Up Question
            </h3>
            <p className="follow-up-quote">“{result.follow_up_question}”</p>
            {result.ethical_note && <p className="muted-caption" style={{ marginTop: "8px" }}>{result.ethical_note}</p>}
          </div>

          <div className="card section-card">
            <SourcesList sources={result.sources} title="Supporting Product Sources" />
          </div>
        </div>
      )}
    </div>
  );
}
