import React from 'react';

const GenerateButton = ({ onClick, disabled = false, loading = false }) => {
  return (
    <button
      onClick={onClick}
      disabled={disabled || loading}
      style={{
        padding: '10px 20px',
        fontSize: '16px',
        fontWeight: 'bold',
        backgroundColor: disabled || loading ? '#ccc' : '#007bff',
        color: 'white',
        border: 'none',
        borderRadius: '4px',
        cursor: disabled || loading ? 'not-allowed' : 'pointer',
        marginTop: '12px',
      }}
    >
      {loading ? 'Generating...' : 'Generate'}
    </button>
  );
};

export default GenerateButton;
