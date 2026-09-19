export default function SourcesList({ sources }) {
  if (!sources || sources.length === 0) return null;

  return (
    <div className="sources-section">
      <h2 className="section-title">Sources</h2>
      <div className="sources-grid">
        {sources.map((source, i) => (
          <div key={i} className="source-card">
            <div className="source-header">
              <span className="source-badge">{source.document_type === "incident" ? "Incident" : "Knowledge"}</span>
              <span className="source-topic">{source.topic}</span>
              {source.relevance_score !== null && (
                <span className="source-score">
                  Relevance: {(source.relevance_score * 100).toFixed(1)}%
                </span>
              )}
            </div>
            <p className="source-file">{source.source}</p>
            <p className="source-preview">{source.chunk_preview}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
