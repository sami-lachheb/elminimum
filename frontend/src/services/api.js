const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8400';

export const generateFiles = async (prompt) => {
  const response = await fetch(`${API_URL}/api/v1/generate`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ prompt }),
  });

  if (!response.ok) {
    const errorData = await response.json();
    throw new Error(errorData.details || errorData.error || 'Generation failed');
  }

  const data = await response.json();
  
  return {
    dockerCompose: data.docker_compose,
    dockerfile: data.dockerfile,
    entrypoint: data.entrypoint,
    generationId: data.generation_id,
    outputPath: data.output_path,
  };
};
