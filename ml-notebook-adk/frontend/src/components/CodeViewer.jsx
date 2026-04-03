import React from 'react';
import useStore from '../store';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8001';

export default function CodeViewer() {
  const { generatedCells } = useStore();

  if (!generatedCells.length) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '3rem' }}>
        <p style={{ fontSize: '1.2rem', marginBottom: '0.5rem' }}>📓</p>
        <p style={{ color: 'var(--text-muted)' }}>No notebook cells were generated. Try running the pipeline again with a clearer prompt.</p>
      </div>
    );
  }

  let codeIdx = 0;

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem', flexWrap: 'wrap', gap: '1rem' }}>
        <div className="card-title" style={{ marginBottom: 0 }}>
          <span className="icon">📓</span>
          Generated Notebook — {generatedCells.length} cells
        </div>
        <div className="button-row" style={{ marginTop: 0 }}>
          <a
            id="download-notebook-btn"
            href={`${API_BASE}/download-notebook`}
            className="btn btn-primary"
            target="_blank"
            rel="noopener noreferrer"
          >
            ⬇️ Download .ipynb
          </a>
          <a
            id="download-zip-btn"
            href={`${API_BASE}/download-zip`}
            className="btn btn-success"
            target="_blank"
            rel="noopener noreferrer"
          >
            📦 Download .zip
          </a>
        </div>
      </div>

      {generatedCells.map((cell, i) => {
        const isCode = cell.cell_type === 'code';
        if (isCode) codeIdx++;
        return (
          <div key={i} className={`code-cell ${cell.cell_type}`}>
            <div className="code-cell-header">
              <span>
                {isCode ? (
                  <><span className="cell-number">In [{codeIdx}]</span> — Python</>
                ) : (
                  '📝 Markdown'
                )}
              </span>
              <span style={{ fontSize: '0.7rem' }}>Cell {i + 1}</span>
            </div>
            <div className="code-cell-body">
              {cell.source}
            </div>
          </div>
        );
      })}

      <div className="button-row" style={{ justifyContent: 'center', marginTop: '2rem', marginBottom: '4rem' }}>
        <a
          href={`${API_BASE}/download-zip`}
          className="btn btn-success"
          style={{ fontSize: '1.1rem', padding: '1rem 2rem' }}
          target="_blank"
          rel="noopener noreferrer"
        >
          📦 Download Complete Package (.ipynb + requirements.txt)
        </a>
      </div>
    </div>
  );
}
