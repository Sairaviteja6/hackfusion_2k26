import React from 'react';
import useStore from '../store';

const EXAMPLES = [
  'Predict house prices using regression on the Boston Housing dataset',
  'Classify customer churn using Random Forest',
  'Cluster iris flowers by species features',
  'Sentiment analysis on movie reviews using NLP',
  'Predict Titanic passenger survival',
  'Exploratory data analysis on the Tips dataset',
  'Time series forecasting of stock prices',
  'Classify spam vs ham SMS messages',
];

export default function PromptInput() {
  const { userPrompt, setUserPrompt, runPipeline, loading } = useStore();

  const handleSubmit = (e) => {
    e.preventDefault();
    runPipeline();
  };

  return (
    <div className="prompt-section">
      <div className="card">
        <div className="card-title">
          <span className="icon">✨</span>
          Describe your ML problem
        </div>
        <form onSubmit={handleSubmit}>
          <textarea
            id="prompt-input"
            className="prompt-textarea"
            value={userPrompt}
            onChange={(e) => setUserPrompt(e.target.value)}
            placeholder="e.g. Build a classifier to predict whether a Titanic passenger survived using features like age, sex, and fare..."
            disabled={loading}
          />
          <div className="button-row">
            <button
              id="analyze-btn"
              type="submit"
              className="btn btn-primary"
              disabled={!userPrompt.trim() || loading}
            >
              🤖 Build Notebook with AI Agents
            </button>
          </div>
        </form>

        <div style={{ marginTop: '1.5rem' }}>
          <label style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.08em', fontWeight: 500 }}>
            Try an example
          </label>
          <div className="example-prompts">
            {EXAMPLES.map((ex, i) => (
              <button
                key={i}
                className="example-chip"
                onClick={() => setUserPrompt(ex)}
                disabled={loading}
              >
                {ex}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
