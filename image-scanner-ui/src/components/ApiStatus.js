import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const ApiStatus = () => {
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchApiStatus();
  }, []);

  const fetchApiStatus = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE_URL}/health`);
      setStatus(response.data);
    } catch (error) {
      setStatus({ status: 'error', error: error.message });
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="api-status">
        <div className="loading">
          <div className="spinner"></div>
          <p>Checking API status...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="api-status">
      <h1>⚡ API Status</h1>
      <div className="card">
        <div className="card-header">
          <h3>Backend Health Check</h3>
          <span className={`status ${status?.status === 'healthy' ? 'status-success' : 'status-error'}`}>
            {status?.status === 'healthy' ? '✅ Healthy' : '❌ Unhealthy'}
          </span>
        </div>
        
        {status?.status === 'healthy' ? (
          <div>
            <p><strong>Database:</strong> {status.database}</p>
            <p><strong>ML Available:</strong> {status.ml_available ? 'Yes' : 'No'}</p>
            <p><strong>Timestamp:</strong> {new Date(status.timestamp).toLocaleString()}</p>
            
            <h4>Available Models:</h4>
            <div className="models-list">
              {status.ml_models?.map((model, index) => (
                <span key={index} className="status status-info">
                  🤖 {model}
                </span>
              ))}
            </div>
          </div>
        ) : (
          <div>
            <p style={{ color: 'var(--error-color)' }}>
              Error: {status?.error || 'Unknown error'}
            </p>
          </div>
        )}
        
        <button className="btn btn-primary" onClick={fetchApiStatus} style={{ marginTop: '1rem' }}>
          🔄 Refresh Status
        </button>
      </div>
    </div>
  );
};

export default ApiStatus;
