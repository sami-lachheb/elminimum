import React from 'react';

const StatusDisplay = ({ status, errorMessage, generationId, outputPath }) => {
  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text).catch(err => {
      console.error('Failed to copy:', err);
    });
  };

  if (status === 'idle') {
    return null;
  }

  if (status === 'loading') {
    return (
      <div
        style={{
          marginTop: '20px',
          padding: '12px',
          backgroundColor: '#e7f3ff',
          border: '1px solid #b3d9ff',
          borderRadius: '4px',
          color: '#004085',
        }}
      >
        <span>⏳ Generating files...</span>
      </div>
    );
  }

  if (status === 'success') {
    return (
      <div
        style={{
          marginTop: '20px',
          padding: '16px',
          backgroundColor: '#d4edda',
          border: '1px solid #c3e6cb',
          borderRadius: '4px',
          color: '#155724',
        }}
      >
        <div style={{ marginBottom: '12px' }}>
          <span>✓ Generation successful! Your files are ready to download.</span>
        </div>
        
        {generationId && (
          <div style={{ marginTop: '12px', fontSize: '14px' }}>
            <strong>Generation ID:</strong>{' '}
            <code
              style={{
                backgroundColor: '#c3e6cb',
                padding: '2px 6px',
                borderRadius: '3px',
                fontFamily: 'monospace',
              }}
            >
              {generationId}
            </code>
          </div>
        )}
        
        {outputPath && (
          <div style={{ marginTop: '8px', fontSize: '14px' }}>
            <strong>Output Path:</strong>{' '}
            <code
              style={{
                backgroundColor: '#c3e6cb',
                padding: '2px 6px',
                borderRadius: '3px',
                fontFamily: 'monospace',
                marginRight: '8px',
              }}
            >
              {outputPath}
            </code>
            <button
              onClick={() => copyToClipboard(outputPath)}
              style={{
                padding: '4px 8px',
                fontSize: '12px',
                backgroundColor: '#28a745',
                color: 'white',
                border: 'none',
                borderRadius: '3px',
                cursor: 'pointer',
              }}
              title="Copy to clipboard"
            >
              📋 Copy
            </button>
          </div>
        )}
      </div>
    );
  }

  if (status === 'error') {
    return (
      <div
        style={{
          marginTop: '20px',
          padding: '12px',
          backgroundColor: '#f8d7da',
          border: '1px solid #f5c6cb',
          borderRadius: '4px',
          color: '#721c24',
        }}
      >
        <span>✗ Error: {errorMessage || 'An error occurred during generation.'}</span>
      </div>
    );
  }

  return null;
};

export default StatusDisplay;
