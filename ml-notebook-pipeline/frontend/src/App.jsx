import React from 'react';
import useStore from './store';
import Stepper from './components/Stepper';
import PromptInput from './components/PromptInput';
import IntentCard from './components/IntentCard';
import DatasetCards from './components/DatasetCards';
import DataPreview from './components/DataPreview';
import CodeViewer from './components/CodeViewer';
import LoadingOverlay from './components/LoadingOverlay';
import ErrorBanner from './components/ErrorBanner';
import './index.css';

const STEP_LABELS = ['Describe', 'Confirm', 'Pick Dataset', 'Preview', 'Notebook'];
const LOADING_MESSAGES = [
  'Parsing your ML intent with Claude AI...',
  'Searching Kaggle for the best datasets...',
  'Downloading & profiling the dataset...',
  'Generating notebook code with Claude AI...',
];

function App() {
  const { currentStep, loading, error, clearError, reset, runDemo, userPrompt } = useStore();

  const renderStep = () => {
    switch (currentStep) {
      case 0: return <PromptInput />;
      case 1: return <IntentCard />;
      case 2: return <DatasetCards />;
      case 3: return <DataPreview />;
      case 4: return <CodeViewer />;
      default: return <PromptInput />;
    }
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>🧪 ML Notebook Builder</h1>
        <p>Describe your ML problem → Get a complete Jupyter notebook</p>
        <div className="button-row" style={{ justifyContent: 'center', marginTop: '1rem' }}>
          <button className="btn btn-demo" onClick={runDemo} disabled={loading}>
            🚀 Demo: Titanic Survival
          </button>
          <button className="btn btn-secondary" onClick={reset} disabled={loading}>
            ↺ Start Over
          </button>
        </div>
      </header>

      <Stepper steps={STEP_LABELS} current={currentStep} />

      <main>
        {renderStep()}
      </main>

      {loading && <LoadingOverlay message={LOADING_MESSAGES[currentStep] || 'Processing...'} />}
      {error && <ErrorBanner message={error} onDismiss={clearError} />}
    </div>
  );
}

export default App;
