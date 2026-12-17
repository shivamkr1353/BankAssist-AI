import { useState } from "react";
import SourcesList from "../components/SourcesList";
import { compareProducts } from "../services/api";

const PRODUCT_OPTIONS = [
  "Savings Accounts",
  "Current Accounts",
  "Credit Cards",
  "Personal Loans",
  "Home Loans",
  "Fixed Deposits",
  "Recurring Deposits",
  "Digital Banking",
];

export default function ComparisonPage() {
  const [productA, setProductA] = useState("Fixed Deposits");
  const [productB, setProductB] = useState("Recurring Deposits");
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  async function handleCompare(e) {
    e.preventDefault();
    if (productA === productB) {
      setError("Please choose two different banking products to compare.");
      return;
    }
    setIsLoading(true);
    setError(null);
    try {
      const data = await compareProducts(productA, productB);
      setResult(data);
    } catch (err) {
      setError(err.message || "Comparison failed.");
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="page-container">
      <div className="page-header-row">
        <div>
          <h2 className="page-title">Banking Product Comparison</h2>
          <p className="page-subtitle">
            Compare any two banking products side-by-side using only uploaded knowledge base documents.
          </p>
        </div>
      </div>

      <form className="card section-card compare-form" onSubmit={handleCompare}>
        <div className="compare-inputs">
          <div className="field-group">
            <label className="field-label">Product A</label>
            <select
              className="select-input full-width"
              value={productA}
              onChange={(e) => setProductA(e.target.value)}
            >
              {PRODUCT_OPTIONS.map((p) => (
                <option key={p} value={p}>
                  {p}
                </option>
              ))}
            </select>
          </div>

          <div className="vs-badge">VS</div>

          <div className="field-group">
            <label className="field-label">Product B</label>
            <select
              className="select-input full-width"
              value={productB}
              onChange={(e) => setProductB(e.target.value)}
            >
              {PRODUCT_OPTIONS.map((p) => (
                <option key={p} value={p}>
                  {p}
                </option>
              ))}
            </select>
          </div>

          <button type="submit" className="btn-primary compare-btn" disabled={isLoading}>
            {isLoading ? "Comparing..." : "Compare Products"}
          </button>
        </div>
      </form>

      {error && <div className="alert alert-error">{error}</div>}

      {isLoading && (
        <div className="card section-card loading-card">
          <span className="spinner-navy"></span>
          <p>Retrieving product brochures and structuring comparison table...</p>
        </div>
      )}

      {!isLoading && result && (
        <>
          <div className="card section-card">
            <h3 className="card-title">Comparison Summary</h3>
            <p className="summary-lead">{result.summary}</p>

            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th style={{ width: "22%" }}>Parameter</th>
                    <th style={{ width: "39%" }}>{result.product_a}</th>
                    <th style={{ width: "39%" }}>{result.product_b}</th>
                  </tr>
                </thead>
                <tbody>
                  {(result.rows || []).map((row, idx) => (
                    <tr key={idx}>
                      <td className="param-cell">{row.parameter}</td>
                      <td className={row.product_a_value === "Not available in uploaded documents." ? "muted-na" : ""}>
                        {row.product_a_value}
                      </td>
                      <td className={row.product_b_value === "Not available in uploaded documents." ? "muted-na" : ""}>
                        {row.product_b_value}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="two-col-grid">
            <div className="card section-card">
              <SourcesList sources={result.sources_a} title={`Sources: ${result.product_a}`} />
            </div>
            <div className="card section-card">
              <SourcesList sources={result.sources_b} title={`Sources: ${result.product_b}`} />
            </div>
          </div>
        </>
      )}
    </div>
  );
}
