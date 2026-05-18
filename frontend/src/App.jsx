import React, { useState } from 'react';
import PromptBox from './components/PromptBox.jsx';
import GenerateButton from './components/GenerateButton.jsx';
import StatusDisplay from './components/StatusDisplay.jsx';
import { generateFiles } from './services/api.js';

const App = () => {
  const [prompt, setPrompt] = useState('');
  const [status, setStatus] = useState('idle');
  const [errorMessage, setErrorMessage] = useState('');
  const [generatedFiles, setGeneratedFiles] = useState(null);

  const handlePromptChange = (value) => {
    setPrompt(value);
  };

  const handleGenerate = async () => {
    // Validate prompt
    if (!prompt.trim()) {
      setStatus('error');
      setErrorMessage('Prompt is required');
      return;
    }

    setStatus('loading');
    setErrorMessage('');

    try {
      const response = await generateFiles(prompt);
      setGeneratedFiles(response);
      setStatus('success');
    } catch (error) {
      setStatus('error');
      setErrorMessage(error instanceof Error ? error.message : 'An error occurred');
    }
  };

  return (
    <div
      style={{
        maxWidth: '800px',
        margin: '0 auto',
        padding: '40px 20px',
        fontFamily: 'Arial, sans-serif',
      }}
    >
      <h1>CTF Challenge Generator</h1>
      <p>Describe your CTF challenge in natural language to generate deployment files.</p>

      <PromptBox
        value={prompt}
        onChange={handlePromptChange}
        disabled={status === 'loading'}
      />

      <GenerateButton
        onClick={handleGenerate}
        disabled={status === 'loading'}
        loading={status === 'loading'}
      />

      <StatusDisplay 
        status={status} 
        errorMessage={errorMessage}
        generationId={generatedFiles?.generationId}
        outputPath={generatedFiles?.outputPath}
      />
    </div>
  );
};

export default App;
