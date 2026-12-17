import { useState } from "react";
import MarkdownRenderer from "../components/MarkdownRenderer";
import SourcesList from "../components/SourcesList";
import { sendChatMessage } from "../services/api";

const EXAMPLE_QUESTIONS = [
  "What are the features of a savings account?",
  "What documents are generally required for a personal loan?",
  "Explain the difference between fixed deposits and recurring deposits.",
  "What are the benefits of digital banking?",
  "What are the charges associated with a credit card?",
  "What are the eligibility conditions for a home loan?",
];

const CATEGORIES = [
  "All",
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

const WELCOME_MESSAGE = {
  role: "assistant",
  content:
    "Welcome to **BankAssist AI** — Your Intelligent Banking Knowledge & Sales Copilot.\n\nAsk any question about savings accounts, loans, credit cards, deposits, digital channels, fees, or customer service procedures. Every answer is grounded strictly in your indexed banking documents with source and page citations.",
  sources: [],
};

export default function AssistantPage() {
  const [messages, setMessages] = useState([WELCOME_MESSAGE]);
  const [input, setInput] = useState("");
  const [category, setCategory] = useState("All");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  async function submitQuestion(questionText) {
    const trimmed = questionText.trim();
    if (!trimmed || isLoading) return;

    setError(null);
    const userMsg = { role: "user", content: trimmed };
    const nextMessages = [...messages, userMsg];
    setMessages(nextMessages);
    setInput("");
    setIsLoading(true);

    try {
      const historyPayload = nextMessages
        .slice(1, -1)
        .slice(-4)
        .map((m) => ({ role: m.role, content: m.content }));

      const res = await sendChatMessage(trimmed, category, historyPayload);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: res.answer,
          sources: res.sources || [],
        },
      ]);
    } catch (err) {
      setError(err.message || "Failed to generate answer. Please check backend connection.");
    } finally {
      setIsLoading(false);
    }
  }

  function handleFormSubmit(e) {
    e.preventDefault();
    submitQuestion(input);
  }

  function handleClear() {
    setMessages([WELCOME_MESSAGE]);
    setError(null);
  }

  return (
    <div className="page-container">
      <div className="page-header-row">
        <div>
          <h2 className="page-title">Banking Knowledge Assistant</h2>
          <p className="page-subtitle">
            Source-grounded answers powered by ChromaDB semantic search and Gemini AI.
          </p>
        </div>
        <div className="header-controls">
          <select
            className="select-input"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            aria-label="Filter by banking category"
          >
            {CATEGORIES.map((cat) => (
              <option key={cat} value={cat}>
                {cat === "All" ? "All Banking Categories" : cat}
              </option>
            ))}
          </select>
          <button className="btn-secondary" onClick={handleClear} disabled={isLoading}>
            Clear Chat
          </button>
        </div>
      </div>

      <div className="examples-bar">
        <span className="examples-label">Suggested questions:</span>
        <div className="chips-row">
          {EXAMPLE_QUESTIONS.map((q) => (
            <button
              key={q}
              className="chip-btn"
              onClick={() => submitQuestion(q)}
              disabled={isLoading}
            >
              {q}
            </button>
          ))}
        </div>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      <div className="chat-thread">
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`chat-bubble ${msg.role === "user" ? "chat-user" : "chat-assistant"}`}
          >
            <div className="chat-role-label">
              {msg.role === "user" ? "Sales Executive" : "BankAssist AI"}
            </div>
            <MarkdownRenderer text={msg.content} />
            {msg.sources && msg.sources.length > 0 && (
              <SourcesList sources={msg.sources} title="Cited Banking Sources" />
            )}
          </div>
        ))}

        {isLoading && (
          <div className="chat-bubble chat-assistant">
            <div className="chat-role-label">BankAssist AI</div>
            <div className="loading-inline">
              <span className="spinner-navy"></span>
              <span>Retrieving banking documents and generating grounded response...</span>
            </div>
          </div>
        )}
      </div>

      <form className="chat-composer" onSubmit={handleFormSubmit}>
        <input
          type="text"
          className="text-input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about savings accounts, loan documents, FD vs RD, charges, or product eligibility..."
          disabled={isLoading}
        />
        <button type="submit" className="btn-primary" disabled={isLoading || !input.trim()}>
          {isLoading ? "Searching..." : "Ask Assistant"}
        </button>
      </form>
    </div>
  );
}
