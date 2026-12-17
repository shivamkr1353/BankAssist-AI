export default function SourcesList({ sources, title = "Retrieved Sources" }) {
  if (!sources || sources.length === 0) return null;

  return (
    <div className="sources-block">
      <div className="sources-block-header">
        <span className="sources-block-title">{title}</span>
        <span className="sources-count-pill">{sources.length} chunks</span>
      </div>
      <div className="sources-grid">
        {sources.map((src, i) => (
          <div key={i} className="source-card">
            <div className="source-card-top">
              <span className="badge badge-navy">
                {src.banking_category || src.topic || "Banking Knowledge"}
              </span>
              {src.page_number && (
                <span className="badge badge-orange">Page {src.page_number}</span>
              )}
              {src.relevance_score !== null && src.relevance_score !== undefined && (
                <span className="source-score">
                  Similarity: {(src.relevance_score * 100).toFixed(1)}%
                </span>
              )}
            </div>
            <div className="source-doc-name">{src.document_name || src.source}</div>
            {src.source && src.source !== src.document_name && (
              <div className="source-origin">{src.source}</div>
            )}
            <p className="source-preview">{src.chunk_preview}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
