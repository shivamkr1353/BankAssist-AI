import { useEffect, useState } from "react";
import { getDashboard } from "../services/api";

export default function DashboardPage({ onNavigate }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadDashboard();
  }, []);

  async function loadDashboard() {
    setLoading(true);
    setError(null);
    try {
      const res = await getDashboard();
      setData(res);
    } catch (err) {
      setError(err.message || "Unable to load dashboard metrics.");
    } finally {
      setLoading(false);
    }
  }

  const quickActions = [
    {
      id: "assistant",
      title: "Banking Assistant",
      desc: "Ask source-grounded questions across product brochures & FAQs.",
      tag: "RAG Q&A",
    },
    {
      id: "compare",
      title: "Product Comparison",
      desc: "Compare two banking products side-by-side across 7 criteria.",
      tag: "Compare",
    },
    {
      id: "sales",
      title: "Sales Copilot",
      desc: "Handle customer objections ethically with transparent disclosures.",
      tag: "Objections",
    },
    {
      id: "insights",
      title: "Customer Insights",
      desc: "Analyze synthetic customer needs & summarize call notes.",
      tag: "Discovery",
    },
    {
      id: "knowledge",
      title: "Knowledge Base",
      desc: "Upload PDF brochures, inspect categories & manage indexed docs.",
      tag: "PDF Upload",
    },
  ];

  return (
    <div className="page-container">
      <div className="page-header-row">
        <div>
          <h2 className="page-title">Executive Banking Dashboard</h2>
          <p className="page-subtitle">
            Real-time overview of your indexed banking knowledge base, categories, and recent activity.
          </p>
        </div>
        <button className="btn-secondary" onClick={loadDashboard} disabled={loading}>
          {loading ? "Refreshing..." : "Refresh Overview"}
        </button>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      <div className="kpi-grid">
        <div className="kpi-card">
          <div className="kpi-label">Total Indexed Documents</div>
          <div className="kpi-value">{loading ? "—" : data?.total_documents ?? 0}</div>
          <div className="kpi-foot">Active PDF &amp; brochure sources in ChromaDB</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Indexed Knowledge Chunks</div>
          <div className="kpi-value">{loading ? "—" : data?.total_chunks ?? 0}</div>
          <div className="kpi-foot">500-char overlapping vectors (384-dim)</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Available Banking Categories</div>
          <div className="kpi-value">
            {loading ? "—" : `${data?.active_categories_count ?? 0} / ${data?.available_categories?.length ?? 10}`}
          </div>
          <div className="kpi-foot">Categories currently populated with docs</div>
        </div>
      </div>

      <section className="card section-card">
        <div className="card-header-row">
          <h3 className="card-title">Quick Access</h3>
          <span className="muted-caption">Launch core BankAssist AI workflows</span>
        </div>
        <div className="quick-grid">
          {quickActions.map((item) => (
            <button
              key={item.id}
              className="quick-card"
              onClick={() => onNavigate(item.id)}
            >
              <span className="badge badge-orange">{item.tag}</span>
              <div className="quick-card-title">{item.title}</div>
              <div className="quick-card-desc">{item.desc}</div>
            </button>
          ))}
        </div>
      </section>

      <div className="two-col-grid">
        <section className="card section-card">
          <div className="card-header-row">
            <h3 className="card-title">Supported Banking Categories</h3>
            <span className="badge badge-navy">10 Domains</span>
          </div>
          <div className="category-list">
            {(data?.available_categories || []).map((cat) => {
              const count = data?.category_breakdown?.[cat] || 0;
              return (
                <div key={cat} className="category-row">
                  <span className="category-name">{cat}</span>
                  <span className={`count-pill ${count > 0 ? "active" : ""}`}>
                    {count} {count === 1 ? "doc" : "docs"}
                  </span>
                </div>
              );
            })}
          </div>
        </section>

        <div className="stack-col">
          <section className="card section-card">
            <div className="card-header-row">
              <h3 className="card-title">Recent Document Uploads</h3>
              <button className="link-btn" onClick={() => onNavigate("knowledge")}>
                Manage All →
              </button>
            </div>
            {data?.recent_uploads?.length ? (
              <div className="activity-list">
                {data.recent_uploads.map((doc) => (
                  <div key={doc.id} className="activity-item">
                    <div className="activity-main">
                      <div className="activity-title">{doc.document_name}</div>
                      <div className="activity-meta">
                        {doc.banking_category} · {doc.chunk_count} chunks
                      </div>
                    </div>
                    <span className="activity-date">{doc.upload_date}</span>
                  </div>
                ))}
              </div>
            ) : (
              <div className="empty-state">
                No documents indexed yet. Visit Knowledge Base to upload PDFs or sync default brochures.
              </div>
            )}
          </section>

          <section className="card section-card">
            <div className="card-header-row">
              <h3 className="card-title">Recent Assistant Queries</h3>
              <button className="link-btn" onClick={() => onNavigate("assistant")}>
                Open Assistant →
              </button>
            </div>
            {data?.recent_queries?.length ? (
              <div className="activity-list">
                {data.recent_queries.map((q, idx) => (
                  <div key={idx} className="activity-item">
                    <div className="activity-main">
                      <div className="activity-title">{q.question}</div>
                      <div className="activity-meta">
                        {q.category} · {q.sources_used} sources cited
                      </div>
                    </div>
                    <span className="activity-date">{q.timestamp}</span>
                  </div>
                ))}
              </div>
            ) : (
              <div className="empty-state">
                No assistant queries recorded yet. Ask a question in Banking Assistant to see live query history.
              </div>
            )}
          </section>
        </div>
      </div>
    </div>
  );
}
