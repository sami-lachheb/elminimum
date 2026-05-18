import React from 'react';

const FileDownloads = ({ dockerCompose, dockerfile, entrypoint }) => {
  const downloadFile = (content, filename) => {
    const element = document.createElement('a');
    element.setAttribute('href', 'data:text/plain;charset=utf-8,' + encodeURIComponent(content));
    element.setAttribute('download', filename);
    element.style.display = 'none';
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  };

  return (
    <div style={{ marginTop: '20px' }}>
      <h3>Download Files</h3>
      <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
        <button
          onClick={() => downloadFile(dockerCompose, 'docker-compose.yml')}
          style={{
            padding: '10px 15px',
            fontSize: '14px',
            backgroundColor: '#28a745',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer',
          }}
        >
          Download docker-compose.yml
        </button>
        <button
          onClick={() => downloadFile(dockerfile, 'Dockerfile')}
          style={{
            padding: '10px 15px',
            fontSize: '14px',
            backgroundColor: '#28a745',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer',
          }}
        >
          Download Dockerfile
        </button>
        <button
          onClick={() => downloadFile(entrypoint, 'entrypoint.sh')}
          style={{
            padding: '10px 15px',
            fontSize: '14px',
            backgroundColor: '#28a745',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer',
          }}
        >
          Download entrypoint.sh
        </button>
      </div>
    </div>
  );
};

export default FileDownloads;
