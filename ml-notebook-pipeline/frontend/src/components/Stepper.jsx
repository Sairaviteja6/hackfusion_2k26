import React from 'react';
import useStore from '../store';

const STEP_ICONS = ['✏️', '🧠', '📊', '🔍', '📓'];

export default function Stepper({ steps, current }) {
  const goToStep = useStore((s) => s.goToStep);

  return (
    <div className="stepper">
      {steps.map((label, i) => (
        <React.Fragment key={i}>
          <div
            className={`step-item ${i === current ? 'active' : ''} ${i < current ? 'completed' : ''}`}
            onClick={() => i < current && goToStep(i)}
            title={i < current ? `Go back to: ${label}` : label}
          >
            <div className="step-circle">
              {i < current ? '✓' : STEP_ICONS[i] || i + 1}
            </div>
            <span className="step-label">{label}</span>
          </div>
          {i < steps.length - 1 && (
            <div className={`step-connector ${i < current ? 'completed' : ''}`} />
          )}
        </React.Fragment>
      ))}
    </div>
  );
}
