// src/pages/Dashboard.js
import React from "react";
import { Link } from "react-router-dom";
import "../styles/Dashboard.css";

const Dashboard = () => {
  return (
    <div className="dashboard-container">
      <h2>Welcome to the Crop AI Dashboard</h2>
      <p>Use AI-powered tools to detect crops and identify diseases.</p>
      <div className="features">
        <div className="feature-card">
          <h3>🌿 Crop Detection</h3>
          <p>Identify different crop types from images.</p>
          <Link to="/crop-detection" className="button">Try Now</Link>
        </div>
        <div className="feature-card">
          <h3>🦠 Crop Disease Detection</h3>
          <p>Detect diseases in your crops and get treatment suggestions.</p>
          <Link to="/disease-detection" className="button">Scan Now</Link>
        </div>
        <div className="feature-card">
          <h3>🌽 Iowa Specific Crops</h3>
          <p>Specialized disease detection for Iowa's most important crops.</p>
          <Link to="/iowa-crops" className="button">Explore</Link>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;