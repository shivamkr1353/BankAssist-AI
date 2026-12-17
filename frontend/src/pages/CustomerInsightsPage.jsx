import { useState } from "react";
import SourcesList from "../components/SourcesList";
import { analyzeCustomerRequirements, summarizeInteraction } from "../services/api";

const SAMPLE_SCENARIO = {
  customer_type: "Salaried individual",
  monthly_income: "₹60,000",
  requirement: "Saving money for future expenses",
  existing_relationship: "No existing relationship with the bank",
  priority: "Easy access to funds",
  additional_notes: "Synthetic scenario for educational product discovery.",
};

const SAMPLE_NOTES =
  "Customer is interested in opening a savings account. Currently maintains an account with another bank. Wants to understand minimum balance requirements and digital banking features. Requested a follow-up next week.";

export default function CustomerInsightsPage() {
  const [activeTab, setActiveTab] = useState("analyze");

  // Requirement Analyzer state
  const [profile, setProfile] = useState(SAMPLE_SCENARIO);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [analyzeError, setAnalyzeError] = useState(null);

  // Interaction Summarizer state
  const [notes, setNotes] = useState(SAMPLE_NOTES);
  const [summaryResult, setSummaryResult] = useState(null);
  const [summarizing, setSummarizing] = useState(false);
  const [summarizeError, setSummarizeError] = useState(null);
  const [copied, setCopied] = useState(false);

  async function handleAnalyze(e) {
    e.preventDefault();
    setAnalyzing(true);
    setAnalyzeError(null);
    try {
      const data = await analyzeCustomerRequirements(profile);
      setAnalysisResult(data);
    } catch (err) {
      setAnalyzeError(err.message || "Requirement analysis failed.");
    } finally {
      setAnalyzing(false);
    }
  }

  async function handleSummarize(e) {
    e.preventDefault();
    setSummarizing(true);
    setSummarizeError(null);
    setCopied(false);
    try {
      const data = await summarizeInteraction(notes);
      setSummaryResult(data);
    } catch (err) {
      setSummarizeError(err.message || "Summarization failed.");
    } finally {
      setSummarizing(false);
    }
  }

  async function handleCopySummary() {
    if (!summaryResult?.formatted_text) return;
    try {
      await navigator.clipboard.writeText(summaryResult.formatted_text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch {
      setSummarizeError("Clipboard access was blocked by the browser.");
    }
  }

  return (
    <div className="page-container">
      <div className="page-header-row">
        <div>
          <h2 className="page-title">Customer Insights &amp; Discovery</h2>
          <p className="page-subtitle">
            Educational product discovery from synthetic profiles and structured sales interaction summarization.
          </p>
        </div>
      </div>

      <div className="tabs-bar">
        <button
          className={`tab-btn ${activeTab === "analyze" ? "active" : ""}`}
          onClick={() => setActiveTab("analyze")}
        >
          Customer Requirement Analyzer
        </button>
        <button
          className={`tab-btn ${activeTab === "summarize" ? "active" : ""}`}
          onClick={() => setActiveTab("summarize")}
        >
          Interaction Summarizer
        </button>
      </div>

      {activeTab === "analyze" && (
        <div className="stack-col">
          <div className="ethical-banner">
            <strong>Educational Discovery Tool Only:</strong> Enter synthetic customer scenarios only. Never enter real account numbers, card numbers, or PANs. This tool does not perform credit underwriting or guarantee product/loan approval.
          </div>

          <form className="card section-card" onSubmit={handleAnalyze}>
            <div className="card-header-row">
              <h3 className="card-title">Synthetic Customer Scenario</h3>
              <button
                type="button"
                className="btn-secondary"
                onClick={() => setProfile(SAMPLE_SCENARIO)}
              >
                Load Sample Scenario
              </button>
            </div>

            <div className="form-two-col">
              <div className="field-group">
                <label className="field-label">Customer Type</label>
                <input
                  type="text"
                  className="text-input"
                  value={profile.customer_type}
                  onChange={(e) => setProfile({ ...profile, customer_type: e.target.value })}
                  required
                />
              </div>
              <div className="field-group">
                <label className="field-label">Monthly Income (Synthetic)</label>
                <input
                  type="text"
                  className="text-input"
                  value={profile.monthly_income}
                  onChange={(e) => setProfile({ ...profile, monthly_income: e.target.value })}
                  placeholder="e.g., ₹60,000"
                />
              </div>
              <div className="field-group">
                <label className="field-label">Primary Requirement</label>
                <input
                  type="text"
                  className="text-input"
                  value={profile.requirement}
                  onChange={(e) => setProfile({ ...profile, requirement: e.target.value })}
                  required
                />
              </div>
              <div className="field-group">
                <label className="field-label">Existing Bank Relationship</label>
                <input
                  type="text"
                  className="text-input"
                  value={profile.existing_relationship}
                  onChange={(e) => setProfile({ ...profile, existing_relationship: e.target.value })}
                  required
                />
              </div>
              <div className="field-group">
                <label className="field-label">Top Priority</label>
                <input
                  type="text"
                  className="text-input"
                  value={profile.priority}
                  onChange={(e) => setProfile({ ...profile, priority: e.target.value })}
                  required
                />
              </div>
              <div className="field-group">
                <label className="field-label">Additional Notes (Optional)</label>
                <input
                  type="text"
                  className="text-input"
                  value={profile.additional_notes}
                  onChange={(e) => setProfile({ ...profile, additional_notes: e.target.value })}
                />
              </div>
            </div>

            <div style={{ marginTop: "16px", display: "flex", justifyContent: "flex-end" }}>
              <button type="submit" className="btn-primary" disabled={analyzing}>
                {analyzing ? "Analyzing Requirements..." : "Analyze Customer Requirements"}
              </button>
            </div>
          </form>

          {analyzeError && <div className="alert alert-error">{analyzeError}</div>}

          {analyzing && (
            <div className="card section-card loading-card">
              <span className="spinner-navy"></span>
              <p>Matching customer needs against banking knowledge base...</p>
            </div>
          )}

          {!analyzing && analysisResult && (
            <div className="stack-col">
              <div className="card section-card">
                <h3 className="card-title">1. Requirement Summary</h3>
                <p className="body-text">{analysisResult.requirement_summary}</p>
                <div className="chips-row" style={{ marginTop: "12px" }}>
                  {(analysisResult.relevant_categories || []).map((cat) => (
                    <span key={cat} className="badge badge-navy">
                      {cat}
                    </span>
                  ))}
                </div>
              </div>

              <div className="card section-card">
                <h3 className="card-title">2. Potentially Relevant Products (Document-Grounded)</h3>
                <div className="rec-grid">
                  {(analysisResult.product_recommendations || []).map((rec, i) => (
                    <div key={i} className="rec-card">
                      <div className="rec-header">
                        <span className="badge badge-orange">{rec.category}</span>
                        <h4 className="rec-title">{rec.product_name}</h4>
                      </div>
                      <p className="body-text"><strong>Why relevant:</strong> {rec.why_relevant}</p>
                      <p className="body-text"><strong>Supporting info:</strong> {rec.supporting_details}</p>
                      <p className="rec-condition"><strong>Conditions to clarify:</strong> {rec.important_conditions}</p>
                    </div>
                  ))}
                </div>
              </div>

              <div className="two-col-grid">
                <div className="card section-card">
                  <h3 className="card-title">3. Missing Information to Clarify</h3>
                  <ul className="clean-list">
                    {(analysisResult.missing_information || []).map((item, i) => (
                      <li key={i}>{item}</li>
                    ))}
                  </ul>
                </div>

                <div className="card section-card">
                  <h3 className="card-title">4. Suggested Discovery Questions</h3>
                  <ul className="clean-list">
                    {(analysisResult.suggested_questions || []).map((q, i) => (
                      <li key={i}>{q}</li>
                    ))}
                  </ul>
                </div>
              </div>

              {analysisResult.disclaimer && (
                <div className="ethical-banner">{analysisResult.disclaimer}</div>
              )}

              <div className="card section-card">
                <SourcesList sources={analysisResult.sources} title="Retrieved Product Evidence" />
              </div>
            </div>
          )}
        </div>
      )}

      {activeTab === "summarize" && (
        <div className="stack-col">
          <div className="ethical-banner">
            <strong>Privacy Reminder:</strong> Use synthetic or anonymized interaction notes only. Do not store real customer account numbers, card numbers, or sensitive personal data.
          </div>

          <form className="card section-card" onSubmit={handleSummarize}>
            <div className="card-header-row">
              <h3 className="card-title">Customer Interaction Notes</h3>
              <button
                type="button"
                className="btn-secondary"
                onClick={() => setNotes(SAMPLE_NOTES)}
              >
                Load Sample Notes
              </button>
            </div>
            <textarea
              className="textarea-input"
              rows={5}
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Paste sales call or branch meeting notes here..."
              required
            />
            <div style={{ marginTop: "14px", display: "flex", justifyContent: "flex-end" }}>
              <button type="submit" className="btn-primary" disabled={summarizing || notes.trim().length < 10}>
                {summarizing ? "Summarizing..." : "Generate Structured Summary"}
              </button>
            </div>
          </form>

          {summarizeError && <div className="alert alert-error">{summarizeError}</div>}

          {summarizing && (
            <div className="card section-card loading-card">
              <span className="spinner-navy"></span>
              <p>Structuring interaction notes into follow-up report...</p>
            </div>
          )}

          {!summarizing && summaryResult && (
            <div className="card section-card">
              <div className="card-header-row">
                <h3 className="card-title">Structured Interaction Summary</h3>
                <button type="button" className="btn-primary" onClick={handleCopySummary}>
                  {copied ? "Copied!" : "Copy Summary"}
                </button>
              </div>

              <div className="summary-grid">
                <div className="summary-block">
                  <div className="summary-label">Customer Requirement</div>
                  <p className="body-text">{summaryResult.customer_requirement}</p>
                </div>

                <div className="summary-block">
                  <div className="summary-label">Products Discussed</div>
                  <div className="chips-row">
                    {(summaryResult.products_discussed || []).map((p, i) => (
                      <span key={i} className="badge badge-navy">{p}</span>
                    ))}
                  </div>
                </div>

                <div className="summary-block">
                  <div className="summary-label">Customer Concerns</div>
                  <ul className="clean-list">
                    {(summaryResult.customer_concerns || []).map((c, i) => (
                      <li key={i}>{c}</li>
                    ))}
                  </ul>
                </div>

                <div className="summary-block">
                  <div className="summary-label">Information Provided</div>
                  <p className="body-text">{summaryResult.information_provided}</p>
                </div>

                <div className="summary-block">
                  <div className="summary-label">Pending Questions</div>
                  <ul className="clean-list">
                    {(summaryResult.pending_questions || []).map((q, i) => (
                      <li key={i}>{q}</li>
                    ))}
                  </ul>
                </div>

                <div className="summary-block">
                  <div className="summary-label">Suggested Next Steps</div>
                  <ul className="clean-list">
                    {(summaryResult.suggested_next_steps || []).map((s, i) => (
                      <li key={i}>{s}</li>
                    ))}
                  </ul>
                </div>
              </div>

              <div className="follow-up-box">
                <div className="summary-label">Follow-up Action</div>
                <p className="body-text" style={{ margin: 0 }}>{summaryResult.follow_up_action}</p>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
