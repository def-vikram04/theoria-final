import React, { useEffect, useState, useRef } from "react";
import { getResults } from "../api";
import "./Results.css";

export default function Results() {
  const [data, setData] = useState(null);
  const [expanded, setExpanded] = useState({});
  const [selected, setSelected] = useState(null);
  const [hovered, setHovered] = useState(null);

  useEffect(() => {
    async function load() {
      // Add small delay to ensure backend has finished processing
      await new Promise(resolve => setTimeout(resolve, 500));
      
      const res = await getResults();
      console.log('Results API response:', res);
      if (res.status !== "empty") {
        console.log('Setting data:', res);
        setData(res);
      } else {
        console.log('No results yet');
      }
    }
    load();
  }, []);

  function toggleExpand(i) {
    setExpanded((p) => ({ ...p, [i]: !p[i] }));
  }

  function copyToClipboard(text) {
    if (!text) return;
    try {
      navigator.clipboard && navigator.clipboard.writeText(text);
    } catch (e) {
      // silently fail
    }
  }

  // Chart helpers
  const svgRef = useRef(null);
  const colors = ["#7c5cff", "#5ad0ff", "#ff7ab6", "#ffd66b", "#6ee7b7", "#ffa36b"];

  function getSegments(counts) {
    if (!counts || typeof counts !== 'object') return [];
    const entries = Object.entries(counts);
    if (entries.length === 0) return [];
    const total = entries.reduce((s, [, v]) => s + v, 0) || 1;
    return entries.map(([k, v], i) => ({
      key: k,
      value: v,
      percent: Math.round((v / total) * 100),
      color: colors[i % colors.length],
    }));
  }

  // PNG chart export removed — we export whole page as PDF instead

  function downloadCSV() {
    if (!result || !result.counts) return;
    const rows = [["Bias","Count","Percent"]];
    const segs = getSegments(result.counts);
    segs.forEach((s) => rows.push([s.key, s.value, `${s.percent}%`]));
    const csv = rows.map((r) => r.map((c) => `"${String(c).replace(/"/g, '""')}"`).join(",")).join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8" });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = "bias-distribution.csv";
    link.click();
  }

  if (!data) {
    return (
      <div className="no-data-container">
        <div className="empty-illustration" />
        <h2>No data to display</h2>
        <p className="empty-sub">Run a detection to see results here.</p>
      </div>
    );
  }

  const result = data.result;
  if (!result || !result.counts) {
    console.error('Missing result or counts:', result);
    return (
      <div className="no-data-container">
        <div className="empty-illustration" />
        <h2>Invalid result data</h2>
        <p className="empty-sub">Result structure is incomplete.</p>
      </div>
    );
  }
  const segments = getSegments(result.counts);

  return (
    <div className="results-container">
      <h2>Last Detection Result</h2>

      <p><b>Date:</b> {data.date}</p>
      

      <div id="results-root" className="results-grid">
        <div className="left-panel">
          <div className="chart-card">
            <svg ref={svgRef} viewBox="0 0 240 240" className="donut-svg" preserveAspectRatio="xMidYMid meet">
              <defs>
                <filter id="shadow" x="-50%" y="-50%" width="200%" height="200%">
                  <feDropShadow dx="0" dy="6" stdDeviation="12" floodColor="#000" floodOpacity="0.4" />
                </filter>
              </defs>
              <g transform="translate(120,120) rotate(-90)">
                {segments.map((s, idx, arr) => {
                  const radius = 88;
                  const c = 2 * Math.PI * radius;
                  const dash = (s.percent / 100) * c;
                  const offset = arr.slice(0, idx).reduce((acc, p) => acc + (p.percent / 100) * c, 0);
                  return (
                    <circle
                      key={s.key}
                      r={radius}
                      cx={0}
                      cy={0}
                      fill="transparent"
                      stroke={s.color}
                      strokeWidth={36}
                      strokeDasharray={`${dash} ${c - dash}`}
                      strokeDashoffset={-offset}
                      strokeLinecap="round"
                      onMouseEnter={() => setHovered(s.key)}
                      onMouseLeave={() => setHovered(null)}
                      onFocus={() => setHovered(s.key)}
                      onBlur={() => setHovered(null)}
                      style={{ cursor: 'pointer', pointerEvents: 'stroke' }}
                    />
                  );
                })}
                <circle r={56} cx={0} cy={0} fill="#07070a" />
              </g>
            </svg>

            <div className="chart-legend">
              {segments.map((s) => (
                <div
                  key={s.key}
                  className={`legend-item ${selected === s.key ? 'active' : ''}`}
                  onClick={() => setSelected(selected === s.key ? null : s.key)}
                  role="button"
                  tabIndex={0}
                  onKeyDown={(e) => { if (e.key === 'Enter') setSelected(selected === s.key ? null : s.key); }}
                >
                  <span className="swatch" style={{ background: s.color }} />
                  <div className="legend-text">
                    <div className="legend-key">{s.key}</div>
                    <div className="legend-sub">{s.value} · {s.percent}%</div>
                  </div>
                </div>
              ))}

              {/* Hover detail for currently hovered segment */}
              {hovered && (() => {
                const s = segments.find(x => x.key === hovered);
                const matches = result.matches.filter((mm) => mm.bias === s.key);
                return (
                  <div className="hover-detail">
                    <div className="hd-key">{s.key} — {s.value} ({s.percent}%)</div>
                    <div className="hd-body">Examples: {matches.slice(0,2).map((mm, ix) => (<span key={ix}>"{mm.match}"{ix < Math.min(1,matches.length-1) ? ', ' : ''}</span>)) || '—'}</div>
                  </div>
                );
              })()}
            </div>

            <div className="chart-actions">
              {/* chart-level actions removed (no CSV here) */}
            </div>
          </div>
        </div>

        <div className="right-panel">
          <div className="original-card">
            <div className="original-label">Original Sentence</div>
            <div className="original-text">{data.text}</div>
            <div className="original-actions">
              <button className="copy-btn small" onClick={() => copyToClipboard(data.text)}>Copy</button>
            </div>
          </div>
          <h3>Detected Biases</h3>

          <table className="results-table">
            <thead>
              <tr>
                <th>Bias Type</th>
                <th>Count</th>
                <th>Percentage</th>
              </tr>
            </thead>

            <tbody>
              {segments.map((s) => (
                <tr key={s.key} className={selected && selected !== s.key ? 'dimmed' : ''}>
                  <td className="bias-name">{s.key}</td>
                  <td>{s.value}</td>
                  <td>
                    <div className="percent-cell">
                      <div
                        className="percent-bar"
                        style={{ width: `${s.percent}%`, boxShadow: selected === s.key ? '0 8px 24px rgba(0,0,0,0.6)' : undefined }}
                      />
                      <span className="percent-label">{s.percent}%</span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          <h3 style={{ marginTop: 24 }}>Bias Analysis</h3>

          {result.matches.map((m, i) => (
            <div key={i} className={`match-box ${expanded[i] ? "expanded" : "collapsed"}`}>
              <div className="match-header">
                <div>
                  <p className="bias-label"><b>Bias:</b> {m.bias}</p>
                  <p className="matched-text">"{m.match}"</p>
                  <p className="suggestion-preview">Suggestion: {m.suggestion || 'No suggestion provided'}</p>
                </div>
                <div className="match-actions">
                  <button className="copy-btn" onClick={() => copyToClipboard(m.match)}>Copy</button>
                  <button className="toggle-btn" onClick={() => toggleExpand(i)}>{expanded[i] ? "Hide" : "Details"}</button>
                </div>
              </div>

              {expanded[i] && (
                <div className="match-body">
                  <p><b>Context:</b> {m.context}</p>
                  <p><b>Explanation:</b> {m.explanation}</p>
                  <p><b>Suggestion:</b> {m.suggestion || 'No suggestion provided'}</p>
                </div>
              )}

              <hr />
            </div>
          ))}

          {/* suggestions are shown compressed under the chart (removed full suggestions card) */}
        </div>
      </div>

      <div className="bottom-actions">
        <div className="bottom-inner">
          <button className="download-btn" onClick={downloadCSV}>Download CSV</button>
          <button className="download-btn" onClick={() => {
            const el = document.getElementById('results-root');
            if (!el) return;
            const w = window.open('', '_blank');
            const printStyles = `
              body{background:#0b0c10;color:#eaf0ff;font-family:Poppins,system-ui,Arial;margin:20px}
              .results-container{width:100%;max-width:720px;margin:0 auto}
              .donut-svg{width:260px;height:260px}
              .original-text{font-family:Georgia,serif;font-size:18px}
            `;
            w.document.write(`<html><head><title>Export result</title><style>${printStyles}</style></head><body>${el.outerHTML}</body></html>`);
            w.document.close();
            setTimeout(()=>{w.print(); w.close();},600);
          }}>Download Page (PDF)</button>
        </div>
      </div>
    </div>
  );
}
