import React from 'react';
import useStore from '../store';

export default function IntentCard() {
  const { parsedIntent } = useStore();

  if (!parsedIntent) return null;

  return (
    <div className="prompt-section">
      <div className="intent-card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1rem' }}>
          <div className="card-title">
            <span className="icon">🧠</span>
            Parsed Intent
          </div>
          <span className="badge">{parsedIntent.task_type}</span>
        </div>

        <div className="intent-field">
          <label>Description</label>
          <p>{parsedIntent.description}</p>
        </div>

        {parsedIntent.target_variable && (
          <div className="intent-field">
            <label>Target Variable</label>
            <p>
              <code style={{ color: 'var(--accent-light)', fontFamily: 'JetBrains Mono, monospace', background: 'rgba(124, 106, 255, 0.1)', padding: '0.15rem 0.4rem', borderRadius: '4px' }}>
                {parsedIntent.target_variable}
              </code>
            </p>
          </div>
        )}

        <div className="intent-field">
          <label>Keywords</label>
          <div className="intent-keywords">
            {parsedIntent.keywords?.map((kw, i) => (
              <span key={i} className="keyword-tag">{kw}</span>
            ))}
          </div>
        </div>

        {parsedIntent.evaluation_metrics?.length > 0 && (
          <div className="intent-field">
            <label>Evaluation Metrics</label>
            <div className="intent-keywords">
              {parsedIntent.evaluation_metrics?.map((m, i) => (
                <span key={i} className="keyword-tag">{m}</span>
              ))}
            </div>
          </div>
        )}

        {parsedIntent.preferred_dataset && (
          <div className="intent-field">
            <label>Preferred Dataset</label>
            <p>{parsedIntent.preferred_dataset}</p>
          </div>
        )}
      </div>
    </div>
  );
}
