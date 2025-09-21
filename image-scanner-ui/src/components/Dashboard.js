import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './Dashboard.css';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [recentScans, setRecentScans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    setLoading(true);
    setError(null);

    try {
      const [statsResponse, recentResponse] = await Promise.all([
        axios.get(`${API_BASE_URL}/stats`),
        axios.get(`${API_BASE_URL}/scans/recent?limit=5`)
      ]);

      setStats(statsResponse.data);
      setRecentScans(recentResponse.data);
    } catch (error) {
      console.error('Dashboard error:', error);
      setError('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="dashboard">
        <div className="loading">
          <div className="spinner"></div>
          <p>Loading dashboard...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="dashboard">
        <div className="card error-card">
          <h3>❌ Error</h3>
          <p>{error}</p>
          <button className="btn btn-primary" onClick={fetchDashboardData}>
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h1>📊 Dashboard</h1>
        <p>Overview of image scanning activity</p>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon">🔍</div>
          <div className="stat-content">
            <h3>{stats?.total_scans || 0}</h3>
            <p>Total Scans</p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">🎯</div>
          <div className="stat-content">
            <h3>{stats?.total_detections || 0}</h3>
            <p>Total Detections</p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">⏱️</div>
          <div className="stat-content">
            <h3>{stats?.average_processing_time?.toFixed(2) || 0}s</h3>
            <p>Avg. Processing Time</p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">🗄️</div>
          <div className="stat-content">
            <h3>{stats?.database_name || 'N/A'}</h3>
            <p>Database</p>
          </div>
        </div>
      </div>

      <div className="recent-scans-section">
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Recent Scans</h3>
            <button className="btn btn-outline" onClick={fetchDashboardData}>
              🔄 Refresh
            </button>
          </div>

          {recentScans.length > 0 ? (
            <div className="recent-scans-list">
              {recentScans.map((scan) => (
                <div key={scan.id} className="scan-item">
                  <div className="scan-info">
                    <h4>{scan.filename}</h4>
                    <p>
                      {scan.detection_count} detections • 
                      {scan.processing_time_seconds}s • 
                      {new Date(scan.scan_timestamp).toLocaleString()}
                    </p>
                  </div>
                  <div className="scan-models">
                    {scan.models_used.map((model, index) => (
                      <span key={index} className="status status-info">
                        {model}
                      </span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="empty-state">
              <p>No scans available. Start by scanning your first image!</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
