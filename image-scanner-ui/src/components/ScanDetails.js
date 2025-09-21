import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import axios from 'axios';
import './ScanDetails.css';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const ScanDetails = () => {
  const { id } = useParams();
  const [scan, setScan] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchScanDetails();
  }, [id]);

  const fetchScanDetails = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.get(`${API_BASE_URL}/scan/${id}`);
      setScan(response.data);
    } catch (error) {
      setError('Failed to load scan details');
      console.error('Error fetching scan details:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="scan-details">
        <div className="loading">
          <div className="spinner"></div>
          <p>Loading scan details...</p>
        </div>
      </div>
    );
  }

  if (error || !scan) {
    return (
      <div className="scan-details">
        <div className="error-message">
          <h2>❌ Error</h2>
          <p>{error || 'Scan not found'}</p>
          <Link to="/history" className="btn btn-primary">
            ← Back to History
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="scan-details">
      <div className="header">
        <Link to="/history" className="btn btn-secondary">
          ← Back to History
        </Link>
        <h1>🔍 Scan Details</h1>
      </div>

      <div className="scan-overview">
        <div className="card">
          <h2>📄 File Information</h2>
          <div className="info-grid">
            <div className="info-item">
              <label>Filename:</label>
              <span>{scan.filename}</span>
            </div>
            <div className="info-item">
              <label>Scan Date:</label>
              <span>{new Date(scan.created_at).toLocaleString()}</span>
            </div>
            <div className="info-item">
              <label>File Size:</label>
              <span>{scan.file_size ? `${(scan.file_size / 1024).toFixed(1)} KB` : 'Unknown'}</span>
            </div>
            <div className="info-item">
              <label>Content Type:</label>
              <span>{scan.content_type || 'Unknown'}</span>
            </div>
          </div>
        </div>
      </div>

      {scan.results && (
        <div className="results-section">
          {scan.results.object_detection && scan.results.object_detection.length > 0 && (
            <div className="card">
              <h2>🔍 Object Detection</h2>
              <div className="objects-grid">
                {scan.results.object_detection.map((obj, index) => (
                  <div key={index} className="object-item">
                    <div className="object-header">
                      <h3>{obj.label}</h3>
                      <span className="confidence">
                        {(obj.confidence * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div className="object-details">
                      <span>📍 Position: ({obj.bbox.x1}, {obj.bbox.y1}) - ({obj.bbox.x2}, {obj.bbox.y2})</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {scan.results.text_extraction && scan.results.text_extraction.extracted_text && (
            <div className="card">
              <h2>📝 Text Extraction</h2>
              <div className="text-results">
                <div className="extracted-text">
                  <h3>Extracted Text:</h3>
                  <div className="text-content">
                    {scan.results.text_extraction.extracted_text}
                  </div>
                </div>
                
                {scan.results.text_extraction.confidence_score && (
                  <div className="text-confidence">
                    <strong>Confidence:</strong> {(scan.results.text_extraction.confidence_score * 100).toFixed(1)}%
                  </div>
                )}
              </div>
            </div>
          )}

          {scan.results.classification && scan.results.classification.predicted_class && (
            <div className="card">
              <h2>🏷️ Image Classification</h2>
              <div className="classification-results">
                <div className="primary-class">
                  <h3>{scan.results.classification.predicted_class}</h3>
                  <span className="confidence">
                    {(scan.results.classification.confidence * 100).toFixed(1)}% confidence
                  </span>
                </div>
                
                {scan.results.classification.top_classes && scan.results.classification.top_classes.length > 1 && (
                  <div className="alternative-classes">
                    <h4>Alternative Classifications:</h4>
                    <div className="classes-list">
                      {scan.results.classification.top_classes.slice(1, 5).map((cls, index) => (
                        <div key={index} className="class-item">
                          <span className="class-name">{cls.class}</span>
                          <span className="class-confidence">{(cls.confidence * 100).toFixed(1)}%</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}

      {(!scan.results || Object.keys(scan.results).length === 0) && (
        <div className="card">
          <h2>ℹ️ No Analysis Results</h2>
          <p>No analysis results were found for this scan.</p>
        </div>
      )}
    </div>
  );
};

export default ScanDetails;
