import React, { useState } from 'react';
import useStore from '../store';
import IntentCard from './IntentCard';
import DatasetCards from './DatasetCards';
import DataPreview from './DataPreview';
import CodeViewer from './CodeViewer';

const TABS = [
  { id: 'notebook', label: '📓 Notebook', icon: '📓' },
  { id: 'intent', label: '🧠 Intent', icon: '🧠' },
  { id: 'datasets', label: '📊 Datasets', icon: '📊' },
  { id: 'preview', label: '🔍 Data Preview', icon: '🔍' },
];

export default function ResultsView() {
  const [activeTab, setActiveTab] = useState('notebook');
  const { parsedIntent, datasets, datasetProfile, generatedCells } = useStore();

  return (
    <div>
      {/* Agent completion summary */}
      <div className="agent-stepper">
        {['🧠 Intent', '📊 Dataset', '📈 EDA', '🤖 Model', '📓 Notebook'].map((label, i) => (
          <React.Fragment key={i}>
            <div className="agent-step done">
              <div className="agent-circle">✓</div>
              <span className="agent-label">{label}</span>
            </div>
            {i < 4 && <div className="agent-connector done" />}
          </React.Fragment>
        ))}
      </div>

      {/* Tabs */}
      <div className="results-tabs">
        {TABS.map((tab) => (
          <button
            key={tab.id}
            className={`results-tab ${activeTab === tab.id ? 'active' : ''}`}
            onClick={() => setActiveTab(tab.id)}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab content */}
      {activeTab === 'notebook' && <CodeViewer />}
      {activeTab === 'intent' && parsedIntent && <IntentCard />}
      {activeTab === 'datasets' && datasets.length > 0 && <DatasetCards />}
      {activeTab === 'preview' && datasetProfile && <DataPreview />}

      {/* Fallback messages */}
      {activeTab === 'intent' && !parsedIntent && (
        <div className="card" style={{ textAlign: 'center', padding: '3rem' }}>
          <p style={{ color: 'var(--text-muted)' }}>Intent data not available in this response.</p>
        </div>
      )}
      {activeTab === 'datasets' && datasets.length === 0 && (
        <div className="card" style={{ textAlign: 'center', padding: '3rem' }}>
          <p style={{ color: 'var(--text-muted)' }}>Dataset search results not available in this response.</p>
        </div>
      )}
      {activeTab === 'preview' && !datasetProfile && (
        <div className="card" style={{ textAlign: 'center', padding: '3rem' }}>
          <p style={{ color: 'var(--text-muted)' }}>Dataset profile not available in this response.</p>
        </div>
      )}
    </div>
  );
}
