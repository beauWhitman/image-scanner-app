import React, { useState, useRef } from 'react';
import axios from 'axios';
import './ImageScanner.css';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const ImageScanner = () => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [scanning, setScanning] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const fileInputRef = useRef(null);

  const handleFileSelect = (event) => {
    const file = event.target.files[0];
    if (file) {
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setResult(null);
      setError(null);
    }
  };

  const handleDrop = (event) => {
    event.preventDefault();
    const file = event.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setResult(null);
      setError(null);
    }
  };

  const handleDragOver = (event) => {
    event.preventDefault();
  };

  const handleScan = async () => {
    if (!selectedFile) return;

    setScanning(true);
    setError(null);

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const response = await axios.post(`${API_BASE_URL}/scan-image`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        timeout: 60000, // 60 second timeout
      });

      setResult(response.data);
    } catch (error) {
      console.error('Scan error:', error);
      setError(error.response?.data?.detail || 'Failed to scan image. Please try again.');
    } finally {
      setScanning(false);
    }
  };

  const resetScanner = () => {
    setSelectedFile(null);
    setPreviewUrl(null);
    setResult(null);
    setError(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  return (
    <div className="image-scanner">
      <div className="scanner-header">
        <h1>🔍 AI Image Scanner</h1>
        <p>Upload an image to analyze with advanced AI models</p>
      </div>

      {!selectedFile ? (
        <div
          className="file-drop-zone"
          onDrop={handleDrop}
          onDragOver={handleDragOver}
          onClick={() => fileInputRef.current?.click()}
        >
          <div className="drop-zone-content">
            <div className="drop-zone-icon">📁</div>
            <h3>Drop an image here or click to select</h3>
            <p>Supports JPG, PNG, GIF, and other image formats</p>
          </div>
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            onChange={handleFileSelect}
            style={{ display: 'none' }}
          />
        </div>
      ) : (
        <div className="scanner-content">
          <div className="image-section">
            <div className="card">
              <div className="card-header">
                <h3 className="card-title">Selected Image</h3>
                <button className="btn btn-outline" onClick={resetScanner}>
                  Select Different Image
                </button>
              </div>
              <div className="image-preview-container">
                <img
                  src={previewUrl}
                  alt="Selected"
                  className="image-preview"
                />
                <div className="image-info">
                  <p><strong>Filename:</strong> {selectedFile.name}</p>
                  <p><strong>Size:</strong> {(selectedFile.size / 1024 / 1024).toFixed(2)} MB</p>
                  <p><strong>Type:</strong> {selectedFile.type}</p>
                </div>
              </div>
              <div className="scan-actions">
                <button
                  className="btn btn-primary"
                  onClick={handleScan}
                  disabled={scanning}
                >
                  {scanning ? (
                    <>
                      <div className="spinner"></div>
                      Analyzing...
                    </>
                  ) : (
                    <>
                      🚀 Start AI Analysis
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>

          {error && (
            <div className="card error-card">
              <h3>❌ Error</h3>
              <p>{error}</p>
            </div>
          )}

          {result && (
            <div className="results-section">
              <div className="card">
                <div className="card-header">
                  <h3 className="card-title">📊 Analysis Results</h3>
                  <div className="result-stats">
                    <span className="status status-success">
                      ✅ {result.detections.length} detections
                    </span>
                    <span className="status status-info">
                      ⏱️ {result.processing_time_seconds}s
                    </span>
                  </div>
                </div>

                <div className="result-content">
                  <div className="annotated-image">
                    <h4>Annotated Image</h4>
                    <img
                      src={`data:image/jpeg;base64,${result.annotated_image_base64}`}
                      alt="Annotated"
                      className="image-preview"
                    />
                  </div>

                  <div className="detections-list">
                    <h4>Detections ({result.detections.length})</h4>
                    {result.detections.length > 0 ? (
                      <div className="detections-grid">
                        {result.detections.map((detection, index) => (
                          <div key={index} className="detection-item">
                            <div className="detection-header">
                              <span className="detection-type">
                                {detection.type === 'object' ? '🎯' : '📝'}
                              </span>
                              <strong>
                                {detection.type === 'object' 
                                  ? detection.class_name 
                                  : `"${detection.text}"`}
                              </strong>
                            </div>
                            <div className="detection-details">
                              <span className="confidence">
                                {(detection.confidence * 100).toFixed(1)}% confidence
                              </span>
                              <span className="model">
                                {detection.model}
                              </span>
                            </div>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <p>No objects or text detected in this image.</p>
                    )}
                  </div>

                  <div className="models-used">
                    <h4>AI Models Used</h4>
                    <div className="models-list">
                      {result.models_used.map((model, index) => (
                        <span key={index} className="status status-info">
                          🤖 {model}
                        </span>
                      ))}
                    </div>
                  </div>

                  {result.image_info?.scene_analysis && (
                    <div className="scene-analysis">
                      <h4>Scene Analysis</h4>
                      <div className="scene-details">
                        <p><strong>Scene Type:</strong> {result.image_info.scene_analysis.scene_type}</p>
                        <p><strong>Object Count:</strong> {result.image_info.scene_analysis.object_count}</p>
                        <p><strong>Image Dimensions:</strong> {result.image_info.width} × {result.image_info.height}</p>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default ImageScanner;
