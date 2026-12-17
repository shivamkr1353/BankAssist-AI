export default function MarkdownRenderer({ text }) {
  if (!text) return null;

  const parseInline = (str) => {
    const parts = str.split(/(\*\*.*?\*\*|`.*?`)/g);
    return parts.map((part, i) => {
      if (part.startsWith("**") && part.endsWith("**")) {
        return <strong key={i}>{part.slice(2, -2)}</strong>;
      }
      if (part.startsWith("`") && part.endsWith("`")) {
        return (
          <code key={i} className="inline-code">
            {part.slice(1, -1)}
          </code>
        );
      }
      return part;
    });
  };

  const lines = text.split("\n");
  const elements = [];
  let listItems = [];
  let isNumbered = false;

  const flushList = () => {
    if (listItems.length > 0) {
      if (isNumbered) {
        elements.push(
          <ol key={`ol-${elements.length}`} className="md-ol">
            {listItems.map((item, idx) => (
              <li key={idx}>{parseInline(item)}</li>
            ))}
          </ol>
        );
      } else {
        elements.push(
          <ul key={`ul-${elements.length}`} className="md-ul">
            {listItems.map((item, idx) => (
              <li key={idx}>{parseInline(item)}</li>
            ))}
          </ul>
        );
      }
      listItems = [];
    }
  };

  lines.forEach((line, idx) => {
    const trimmed = line.trim();
    if (!trimmed) {
      flushList();
      return;
    }

    if (trimmed.startsWith("### ") || trimmed.startsWith("## ") || trimmed.startsWith("# ")) {
      flushList();
      const headerText = trimmed.replace(/^#+\s*/, "");
      elements.push(
        <h4 key={idx} className="md-heading">
          {parseInline(headerText)}
        </h4>
      );
    } else if (/^[*-]\s+/.test(trimmed)) {
      if (isNumbered) flushList();
      isNumbered = false;
      listItems.push(trimmed.replace(/^[*-]\s+/, ""));
    } else if (/^\d+\.\s+/.test(trimmed)) {
      if (!isNumbered) flushList();
      isNumbered = true;
      listItems.push(trimmed.replace(/^\d+\.\s+/, ""));
    } else {
      flushList();
      elements.push(
        <p key={idx} className="md-p">
          {parseInline(trimmed)}
        </p>
      );
    }
  });

  flushList();
  return <div className="md-content">{elements}</div>;
}
