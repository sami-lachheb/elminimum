import React from 'react';

const PromptBox = ({ value, onChange, disabled = false }) => {
  return (
    <textarea
      value={value}
      onChange={(e) => onChange(e.target.value)}
      disabled={disabled}
      placeholder="Describe your CTF challenge in natural language..."
      style={{
        width: '100%',
        minHeight: '150px',
        padding: '12px',
        fontSize: '14px',
        fontFamily: 'monospace',
        border: '1px solid #ccc',
        borderRadius: '4px',
        resize: 'vertical',
      }}
    />
  );
};

export default PromptBox;
