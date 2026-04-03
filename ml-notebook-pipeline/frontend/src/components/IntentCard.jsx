import React, { useState } from 'react';
import useStore from '../store';

export default function IntentCard() {
  const { parsedIntent, searchDatasets, loading, setUserPrompt, goToStep } = useStore();
  const [editing, setEditing] = useState(false);
  const [editedDesc, setEditedDesc] = useState(parsedIntent?.description || '');

  if (!parsedIntent) return null;

  const handleEdit = () => {
    setEditing(true);
    setEditedDesc(parsedIntent.description);
  };

  const handleSave = () => {
    // Re-parse with modified description
    setUserPrompt(editedDesc);
    goToStep(0);
  };

  return (
    <div className="prompt-section">
      <div className="intent-card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1rem' }}>
          <div className="card-title">
            <span className="icon">🧠</span>
            What I Understood
          </div>
          <span className="badge">{parsedIntent.task_type}</span>
        </div>

        <div className="intent-field">
          <label>Description</label>
          {editing ? (
            <textarea
              className="prompt-textarea"
              style={{ minHeight: '80px', marginTop: '0.3rem' }}
              value={editedDesc}
              onChange={(e) => setEditedDesc(e.target.value)}
            />
          ) : (
            <p>{parsedIntent.description}</p>
          )}
        </div>

        {parsedIntent.target_variable && (
          <div className="intent-field">
            <label>Target Variable</label>
            <p><code style={{ color: 'var(--accent-light)', fontFamily: 'JetBrains Mono, monospace' }}>{parsedIntent.target_variable}</code></p>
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

        <div className="intent-field">
          <label>Evaluation Metrics</label>
          <div className="intent-keywords">
            {parsedIntent.evaluation_metrics?.map((m, i) => (
              <span key={i} className="keyword-tag">{m}</span>
            ))}
          </div>
        </div>

        <div className="button-row">
          {editing ? (
            <>
              <button className="btn btn-primary" onClick={handleSave}>Re-analyze</button>
              <button className="btn btn-secondary" onClick={() => setEditing(false)}>Cancel</button>
            </>
          ) : (
            <>
              <button className="btn btn-primary" onClick={searchDatasets} disabled={loading}>
                ✅ Looks good — Find Datasets
              </button>
              <button className="btn btn-secondary" onClick={handleEdit}>
                ✏️ Edit
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
