import React from 'react';
import useStore from '../store';

const AGENT_DESCRIPTIONS = {
  'Intent Parser': 'Analyzing your description and extracting ML task details...',
  'Dataset Finder': 'Searching Kaggle for the best matching datasets...',
  'EDA Generator': 'Creating exploratory data analysis visualizations...',
  'Model Builder': 'Building and training machine learning models...',
  'Notebook Assembler': 'Assembling everything into a complete notebook...',
};

export default function ProcessingView() {
  const { agentProgress, currentAgent, userPrompt } = useStore();

  return (
    <div className="processing-container">
      <div className="processing-title">🤖 AI Agents Working...</div>
      <div className="processing-subtitle">
        Building your notebook for: <em>"{userPrompt.slice(0, 80)}{userPrompt.length > 80 ? '...' : ''}"</em>
      </div>

      <div className="agent-timeline">
        {agentProgress.map((agent, i) => (
          <div key={i} className={`timeline-item ${agent.status}`}>
            <div className="timeline-dot">
              {agent.status === 'done' ? '✓' : agent.icon}
            </div>
            <div className="timeline-info">
              <div className="timeline-agent-name">{agent.agent}</div>
              <div className="timeline-status">
                {agent.status === 'done'
                  ? 'Complete'
                  : agent.status === 'active'
                  ? AGENT_DESCRIPTIONS[agent.agent] || 'Processing...'
                  : agent.status === 'error'
                  ? 'Failed'
                  : 'Waiting...'}
              </div>
            </div>
            {agent.status === 'done' && (
              <span className="timeline-checkmark">✓</span>
            )}
            {agent.status === 'active' && (
              <div className="mini-spinner" />
            )}
          </div>
        ))}
      </div>

      <p style={{ 
        color: 'var(--text-muted)', 
        fontSize: '0.8rem', 
        marginTop: '2.5rem',
        fontStyle: 'italic' 
      }}>
        This may take 30-60 seconds — 5 specialized agents are collaborating to build your notebook.
      </p>
    </div>
  );
}
