import React from "react";
import { Link } from "react-router-dom";
import "../styles/Footer.css";

const Footer = () => {
  return (
    <footer className="footer">
      <div className="footer-content">
        <p>&copy; {new Date().getFullYear()} Crop AI Dashboard. All rights reserved.</p>
        <ul>
          <li><Link to="/authors">Authors</Link></li>
        </ul>
      </div>
      <p className="disclaimer">⚠️ Our AI can make mistakes. Please verify results with an expert for critical decisions.</p>
    </footer>
  );
};

export default Footer;