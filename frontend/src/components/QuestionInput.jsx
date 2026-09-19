import { useState } from "react";

const EXAMPLE_QUESTIONS = [
  "What is SAP S/4HANA?",
  "What is Order-to-Cash?",
  "What are the main steps in the O2C process?",
  "What is SAP SD?",
  "What is SAP MM?",
  "Why might a sales order fail?",
  "What is customer master data?",
  "What is the difference between SAP SD and SAP MM?",
  "What is Procure-to-Pay?",
  "What is SAP FI?",
];

export default function QuestionInput({ onAsk, isLoading }) {
  const [question, setQuestion] = useState("");

  function handleSubmit(e) {
    e.preventDefault();
    if (question.trim() && !isLoading) {
      onAsk(question.trim());
    }
  }

  function handleExampleClick(q) {
    setQuestion(q);
    onAsk(q);
  }

  return (
    <div className="question-section">
      <form onSubmit={handleSubmit} className="question-form">
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about SAP, business processes, or troubleshooting..."
          className="question-input"
          disabled={isLoading}
        />
        <button type="submit" className="ask-btn" disabled={isLoading || !question.trim()}>
          {isLoading ? (
            <span className="btn-loading">
              <span className="spinner"></span>
              Processing...
            </span>
          ) : (
            "Ask"
          )}
        </button>
      </form>

      <div className="examples">
        <p className="examples-label">Try an example:</p>
        <div className="examples-grid">
          {EXAMPLE_QUESTIONS.map((q, i) => (
            <button
              key={i}
              className="example-chip"
              onClick={() => handleExampleClick(q)}
              disabled={isLoading}
            >
              {q}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
