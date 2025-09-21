import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import ImageUpload from './components/ImageUpload';
import './App.css';

// Main application component for AI Image Scanner
// Navigation between Upload, History, and Scan Detail pages
// Clean, professional design with header navigation

function App() {
  return (
    <Router>
      <div className="App">
        <header className="app-header">
          <h1>AI Image Scanner</h1>
          <nav>
            <Link to="/" className="nav-link">Upload & Scan</Link>
            <Link to="/history" className="nav-link">Scan History</Link>
          </nav>
        </header>
        
        <main className="main-content">
          <Routes>
            <Route path="/" element={<ImageUpload />} />
            <Route path="/history" element={<div>Scan History - Coming Soon</div>} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
