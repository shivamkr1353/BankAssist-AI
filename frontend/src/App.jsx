import { useCallback, useEffect, useState } from "react";
import {
  ChatIcon,
  CompareIcon,
  DashboardIcon,
  FolderIcon,
  MenuIcon,
  ShieldIcon,
  UsersIcon,
} from "./components/Icons";
import AssistantPage from "./pages/AssistantPage";
import ComparisonPage from "./pages/ComparisonPage";
import CustomerInsightsPage from "./pages/CustomerInsightsPage";
import DashboardPage from "./pages/DashboardPage";
import KnowledgeBasePage from "./pages/KnowledgeBasePage";
import SalesCopilotPage from "./pages/SalesCopilotPage";
import { checkHealth } from "./services/api";
import "./index.css";

const NAV_ITEMS = [
  { id: "dashboard", label: "Dashboard", Icon: DashboardIcon },
  { id: "assistant", label: "Banking Assistant", Icon: ChatIcon },
  { id: "compare", label: "Product Comparison", Icon: CompareIcon },
  { id: "sales", label: "Sales Copilot", Icon: ShieldIcon },
  { id: "insights", label: "Customer Insights", Icon: UsersIcon },
  { id: "knowledge", label: "Knowledge Base", Icon: FolderIcon },
];

export default function App() {
  const [activePage, setActivePage] = useState("dashboard");
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [health, setHealth] = useState({
    status: "checking",
    collection_count: 0,
    document_count: 0,
    llm_configured: false,
  });

  const refreshHealth = useCallback(async () => {
    try {
      const data = await checkHealth();
      setHealth({
        status: "connected",
        collection_count: data.collection_count,
        document_count: data.document_count,
        llm_configured: data.llm_configured,
      });
    } catch {
      setHealth((prev) => ({ ...prev, status: "disconnected" }));
    }
  }, []);

  useEffect(() => {
    refreshHealth();
  }, [refreshHealth]);

  function handleNavigate(pageId) {
    setActivePage(pageId);
    setMobileMenuOpen(false);
  }

  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileMenuOpen ? "open" : ""}`}>
        <div className="brand-box">
          <img src="/favicon.svg" alt="BankAssist AI Logo" className="brand-logo" />
          <div>
            <div className="brand-name">BankAssist AI</div>
            <div className="brand-tag">Banking Intelligence &amp; Sales Copilot</div>
          </div>
        </div>

        <nav className="sidebar-nav" aria-label="Primary Navigation">
          {NAV_ITEMS.map(({ id, label, Icon }) => (
            <button
              key={id}
              className={`nav-item ${activePage === id ? "active" : ""}`}
              onClick={() => handleNavigate(id)}
            >
              <Icon size={18} />
              <span>{label}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <div className="health-card">
            <div className="health-row">
              <span className={`status-dot ${health.status}`} />
              <span className="health-label">
                {health.status === "connected"
                  ? "API Connected"
                  : health.status === "checking"
                  ? "Checking API..."
                  : "API Offline"}
              </span>
            </div>
            {health.status === "connected" && (
              <div className="health-meta">
                {health.document_count} docs · {health.collection_count} chunks
              </div>
            )}
          </div>
          <div className="disclaimer-mini">
            Educational portfolio demo using public sample brochures and synthetic scenarios. Not affiliated with any bank.
          </div>
        </div>
      </aside>

      {mobileMenuOpen && (
        <div
          className="mobile-backdrop"
          onClick={() => setMobileMenuOpen(false)}
          aria-hidden="true"
        />
      )}

      <div className="workspace">
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="mobile-menu-btn"
              onClick={() => setMobileMenuOpen((v) => !v)}
              aria-label="Toggle navigation menu"
            >
              <MenuIcon size={20} />
            </button>
            <div>
              <h1 className="topbar-title">BankAssist AI</h1>
              <p className="topbar-tagline">Your Intelligent Banking Knowledge &amp; Sales Copilot</p>
            </div>
          </div>
          <div className="topbar-right">
            <span className="env-pill">
              RAG: all-MiniLM-L6-v2 · ChromaDB · Gemini
            </span>
          </div>
        </header>

        <main className="main-content">
          {activePage === "dashboard" && <DashboardPage onNavigate={handleNavigate} />}
          {activePage === "assistant" && <AssistantPage />}
          {activePage === "compare" && <ComparisonPage />}
          {activePage === "sales" && <SalesCopilotPage />}
          {activePage === "insights" && <CustomerInsightsPage />}
          {activePage === "knowledge" && (
            <KnowledgeBasePage onDocumentsUpdated={refreshHealth} />
          )}
        </main>

        <footer className="app-footer">
          <span>
            BankAssist AI – Banking Intelligence &amp; Sales Copilot · Portfolio RAG Demonstration (Synthetic Scenarios &amp; Public Reference Brochures Only)
          </span>
        </footer>
      </div>
    </div>
  );
}
