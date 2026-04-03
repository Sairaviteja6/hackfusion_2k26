import React from 'react';
import useStore from '../store';

export default function DatasetCards() {
  const { datasets } = useStore();

  if (!datasets.length) return null;

  return (
    <div>
      <div className="card-title" style={{ marginBottom: '1.5rem' }}>
        <span className="icon">📊</span>
        AI-Ranked Datasets
      </div>

      <div className="dataset-grid">
        {datasets.map((ds, i) => (
          <div key={i} className="dataset-card">
            {ds.ai_rank && <div className="rank">#{ds.ai_rank}</div>}
            <h3>{ds.title || ds.ref}</h3>
            <div className="meta">
              {ds.size && <span>📦 {ds.size}</span>}
              {ds.download_count > 0 && <span>⬇️ {ds.download_count.toLocaleString()}</span>}
              {ds.vote_count > 0 && <span>⭐ {ds.vote_count}</span>}
            </div>
            {ds.ai_reason && (
              <div className="ai-reason">
                💡 {ds.ai_reason}
              </div>
            )}
            <div style={{ marginTop: '0.5rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
              {ds.ref}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
