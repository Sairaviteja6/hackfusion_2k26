import React, { useState } from 'react';
import useStore from './store';
import PromptInput from './components/PromptInput';
import ProcessingView from './components/ProcessingView';
import ResultsView from './components/ResultsView';
import ErrorBanner from './components/ErrorBanner';
import './index.css';

function App() {
  const { currentStep, loading, error, clearError, reset, runDemo } = useStore();

  const renderStep = () => {
    switch (currentStep) {
      case 0:
        return <PromptInput />;
      case 1:
        return <ProcessingView />;
      case 2:
        return <ResultsView />;
      default:
        return <PromptInput />;
    }
  };

  return (
    <div className="app-container">
      {/* Ambient particles */}
      {Array.from({ length: 6 }).map((_, i) => (
        <div
          key={i}
          className="particle"
          style={{
            left: `${10 + i * 15}%`,
            animationDelay: `${i * 2.5}s`,
            animationDuration: `${12 + i * 3}s`,
          }}
        />
      ))}

      <header className="app-header">
        <div className="badge-adk">Powered by Google ADK + Gemini</div>
        <h1>🧪 ML Notebook Builder</h1>
        <p className="subtitle">Describe your ML problem → Get a complete Jupyter notebook</p>
        <p className="subtitle" style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '0.3rem' }}>
          Multi-agent AI pipeline: Intent → Dataset → EDA → Model → Notebook
        </p>
        <div className="button-row" style={{ justifyContent: 'center', marginTop: '1rem' }}>
          <button className="btn btn-demo" onClick={runDemo} disabled={loading}>
            🚀 Demo: Titanic Survival
          </button>
          <button className="btn btn-secondary" onClick={reset} disabled={loading}>
            ↺ Start Over
          </button>
        </div>
      </header>

      <main>
        {renderStep()}
      </main>

      {error && <ErrorBanner message={error} onDismiss={clearError} />}
    </div>
  );
}

export default App;
