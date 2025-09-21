import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import './ScanHistory.css';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const ScanHistory = () => {
  const [scans, setScans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);

  useEffect(() => {
    fetchScans();
  }, [page]);

  const fetchScans = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.get(`${API_BASE_URL}/scans?page=${page}&limit=10`);
      setScans(response.data.scans || []);
      setTotalPages(Math.ceil((response.data.total || 0) / 10));
    } catch (error) {
      setError('Failed to load scan history');
      console.error('Error fetching scans:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString();
  };

  const getStatusIcon = (hasObjects, hasText) => {
    if (hasObjects && hasText) return '🔍📝';
    if (hasObjects) return '🔍';
    if (hasText) return '📝';
    return '👁️';
  };

  if (loading) {
    return (
      <div className="scan-history">
        <div className="loading">
          <div className="spinner"></div>
          <p>Loading scan history...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="scan-history">
        <h1>� Scan History</h1>
        <div className="error-message">
          <p>{error}</p>
          <button className="btn btn-primary" onClick={fetchScans}>
            🔄 Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="scan-history">
      <h1>🕒 Scan History</h1>
      
      {scans.length === 0 ? (
        <div className="empty-state">
          <p>No scans found. Start by scanning your first image!</p>
          <Link to="/scanner" className="btn btn-primary">
            📸 Start Scanning
          </Link>
        </div>
      ) : (
        <>
          <div className="scan-list">
            {scans.map((scan) => (
              <div key={scan._id} className="scan-item">
                <div className="scan-icon">
                  {getStatusIcon(
                    scan.results?.object_detection?.length > 0,
                    scan.results?.text_extraction?.extracted_text
                  )}
                </div>
                
                <div className="scan-info">
                  <h3>{scan.filename}</h3>
                  <p className="scan-date">{formatDate(scan.created_at)}</p>
                  
                  <div className="scan-summary">
                    {scan.results?.object_detection?.length > 0 && (
                      <span className="result-badge">
                        🔍 {scan.results.object_detection.length} objects
                      </span>
                    )}
                    {scan.results?.text_extraction?.extracted_text && (
                      <span className="result-badge">
                        📝 Text detected
                      </span>
                    )}
                    {scan.results?.classification?.predicted_class && (
                      <span className="result-badge">
                        🏷️ {scan.results.classification.predicted_class}
                      </span>
                    )}
                  </div>
                </div>
                
                <div className="scan-actions">
                  <Link 
                    to={`/scan/${scan._id}`} 
                    className="btn btn-secondary"
                  >
                    View Details
                  </Link>
                </div>
              </div>
            ))}
          </div>
          
          {totalPages > 1 && (
            <div className="pagination">
              <button 
                className="btn btn-secondary"
                onClick={() => setPage(p => Math.max(1, p - 1))}
                disabled={page === 1}
              >
                ← Previous
              </button>
              
              <span className="page-info">
                Page {page} of {totalPages}
              </span>
              
              <button 
                className="btn btn-secondary"
                onClick={() => setPage(p => Math.min(totalPages, p + 1))}
                disabled={page === totalPages}
              >
                Next →
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
};

export default ScanHistory;
