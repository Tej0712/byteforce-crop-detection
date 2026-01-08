import React from "react";
import { Link } from "react-router-dom";
import "../styles/Dashboard.css"; // Keep using the same CSS file

const Layout = ({ children }) => {
  return (
    <div className="dashboard-container">
      <nav className="navbar">
        <h1>🌱 Crop AI Dashboard</h1>
        <ul>
          <li><Link to="/">Home</Link></li>
          <li><Link to="/crop-detection">Crop Detection</Link></li>
          <li><Link to="/disease-detection">Crop Disease Detection</Link></li>
        </ul>
      </nav>
      <div className="content">{children}</div>
    </div>
  );
};

export default Layout;