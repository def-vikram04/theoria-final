import React, { useEffect, useState, useMemo } from "react";
import { getHistory } from "../api";
import { useNavigate } from "react-router-dom";
import "./Dashboard.css";

export default function Dashboard() {
  const [history, setHistory] = useState([]);
  const [query, setQuery] = useState("");
  const [expandedRows, setExpandedRows] = useState({});
  const navigate = useNavigate();

  useEffect(() => {
    async function load() {
      const data = await getHistory();
      if (data && data.history) {
        setHistory(data.history.reverse()); // latest first
      }
    }
    load();
  }, []);

  const total = history.length;
  const latestDate = total > 0 ? history[0].date : null;

  // filter by sentence text or bias name
  const filtered = useMemo(() => {
    if (!query.trim()) return history;
    const q = query.toLowerCase();
    return history.filter((item) => {
      if (item.text && item.text.toLowerCase().includes(q)) return true;
      const biases = Object.keys(item.result.counts || {});
      return biases.some((b) => b.toLowerCase().includes(q));
    });
  }, [history, query]);

  function toggleRow(i) {
    setExpandedRows((p) => ({ ...p, [i]: !p[i] }));
  }

  function openResult() {
    // navigate to the results page (uses existing route)
    navigate('/home/results');
  }

  return (
    <div className="dashboard-container">
      <div className="dashboard-header">
        <h2>Analysis History</h2>

        <div className="header-meta">
          <div className="stat">
            <div className="stat-value">{total}</div>
            <div className="stat-label">Total Analyses</div>
          </div>

          <div className="search-box">
            <input
              className="search-input"
              placeholder="Search sentence or bias..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>
        </div>
      </div>

      {filtered.length === 0 ? (
        <div className="no-data-card">
          <p className="no-data">No analysis found.</p>
          <p className="no-data-sub">Try a different search or run a new detection.</p>
        </div>
      ) : (
        <div className="history-card">
          <table className="history-table">
            <thead>
              <tr>
                <th className="th-sentence">Sentence</th>
                <th className="th-summary">Biases</th>
                <th className="th-date">Date</th>
                <th className="th-actions">Actions</th>
              </tr>
            </thead>

            <tbody>
              {filtered.map((item, index) => (
                <React.Fragment key={index}>
                  <tr
                    className={`history-row ${expandedRows[index] ? 'open' : ''}`}
                    style={{ ['--order']: index }}
                    tabIndex={0}
                    onClick={() => openResult()}
                    onKeyDown={(e) => { if (e.key === 'Enter') openResult(); }}
                  >
                    <td className="sentence-cell" title={item.text}>
                      <div style={{display:'flex',alignItems:'center',gap:10,marginBottom:8}}>
                        <span className="test-badge">{`Test #${total - index}`}</span>
                        
                      </div>
                      <div>
                        <div className="sentence-primary">{item.text}</div>
                      </div>
                    </td>

                    <td>
                      <div className="tags-wrap">
                        {Object.keys(item.result.counts).map((b) => (
                          <span key={b} className="bias-tag">
                            {b} <span className="tag-count">{item.result.counts[b]}</span>
                          </span>
                        ))}
                      </div>
                    </td>

                    <td className="date-cell">{item.date}</td>

                    <td className="actions-cell">
                      <button
                        className="btn ghost"
                        onClick={(e) => { e.stopPropagation(); toggleRow(index); }}
                      >
                        {expandedRows[index] ? 'Hide' : 'Preview'}
                      </button>
                      
                    </td>
                  </tr>

                  {expandedRows[index] && (
                    <tr className="history-detail">
                      <td colSpan={4} className="detail-cell">
                        <div className="detail-grid">
                          <div className="detail-block">
                            <h4>Top Biases</h4>
                            <div className="tags-wrap">
                              {Object.keys(item.result.counts).map((b) => (
                                <span key={b} className="bias-tag small">
                                  {b} <span className="tag-count">{item.result.counts[b]}</span>
                                </span>
                              ))}
                            </div>
                          </div>

                          <div className="detail-block">
                            <h4>Match Examples</h4>
                            <ul className="examples-list">
                              {item.result.matches && item.result.matches.slice(0,3).map((m, i) => (
                                <li key={i} className="example-item">"{m.match}" — <span className="ex-bias">{m.bias}</span></li>
                              ))}
                            </ul>
                          </div>

                          <div className="detail-block">
                            <h4>Quick Actions</h4>
                            <div className="detail-actions">
                              <button className="btn">Re-run</button>
                              <button className="btn">Export</button>
                            </div>
                          </div>
                        </div>
                      </td>
                    </tr>
                  )}
                </React.Fragment>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
