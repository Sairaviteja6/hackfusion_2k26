import React, { useEffect } from 'react';

export default function ErrorBanner({ message, onDismiss }) {
  useEffect(() => {
    const timer = setTimeout(onDismiss, 10000);
    return () => clearTimeout(timer);
  }, [message, onDismiss]);

  return (
    <div className="error-banner">
      <span>⚠️ {message}</span>
      <button onClick={onDismiss}>✕</button>
    </div>
  );
}
