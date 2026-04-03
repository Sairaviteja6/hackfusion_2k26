import React from 'react';
import useStore from '../store';

export default function DataPreview() {
  const { datasetProfile, generateCode, selectedDataset, loading } = useStore();

  if (!datasetProfile) return null;
  const { filename, shape, columns, dtypes, null_counts, sample_rows } = datasetProfile;

  return (
    <div>
      <div className="card">
        <div className="card-title">
          <span className="icon">🔍</span>
          Dataset Preview — {selectedDataset?.title || filename}
        </div>

        <div className="shape-badge">
          📐 Shape: <span>{shape[0]} rows × {shape[1]} columns</span>
        </div>

        {/* Sample Rows Table */}
        <div className="preview-table-wrapper">
          <table className="preview-table">
            <thead>
              <tr>
                {columns.map((col, i) => (
                  <th key={i}>{col}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {sample_rows.slice(0, 10).map((row, i) => (
                <tr key={i}>
                  {columns.map((col, j) => (
                    <td key={j}>{row[col] !== null && row[col] !== undefined ? String(row[col]) : '—'}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Column Info */}
        <div style={{ marginTop: '1.5rem' }}>
          <label style={{ display: 'block', fontSize: '0.8rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: '0.75rem' }}>
            Column Details
          </label>
          <div className="column-info">
            {columns.map((col, i) => (
              <div key={i} className="col-info-item">
                <span className="col-name">{col}</span>
                <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                  <span className="col-type">{dtypes[col]}</span>
                  {null_counts[col] > 0 && (
                    <span style={{ fontSize: '0.7rem', color: 'var(--warning)' }}>
                      {null_counts[col]} nulls
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="button-row">
          <button className="btn btn-primary" onClick={generateCode} disabled={loading}>
            ⚡ Generate Notebook
          </button>
        </div>
      </div>
    </div>
  );
}
