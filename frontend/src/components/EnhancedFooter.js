import React from "react";
import { Link } from "react-router-dom";
import "../styles/EnhancedFooter.css";

const EnhancedFooter = () => {
  return (
    <footer className="enhanced-footer">
      <div className="footer-container">
        <div className="footer-top">
          <div className="footer-logo">
            <Link to="/">
              <span className="logo-text">🌿 Crop AI Dashboard</span>
            </Link>
          </div>
          
          <div className="footer-nav-container">
            <div className="footer-nav">
              <h4>About Us</h4>
              <ul>
                <li><Link to="/about">Our Story</Link></li>
                <li><Link to="/team">Our Team</Link></li>
                <li><Link to="/technology">Technology</Link></li>
                <li><Link to="/blog">Blog</Link></li>
              </ul>
            </div>
            
            <div className="footer-nav">
              <h4>Services</h4>
              <ul>
                <li><Link to="/crop-detection">Crop Detection</Link></li>
                <li><Link to="/disease-detection">Disease Detection</Link></li>
                <li><Link to="/iowa-crops">Iowa Specific Crops</Link></li>
                <li><Link to="/analytics">Analytics Dashboard</Link></li>
              </ul>
            </div>
            
            <div className="footer-nav">
              <h4>Support</h4>
              <ul>
                <li><Link to="/help">Help Center</Link></li>
                <li><Link to="/faq">FAQs</Link></li>
                <li><Link to="/contact">Contact Us</Link></li>
                <li><Link to="/documentation">API Documentation</Link></li>
              </ul>
            </div>
            
            <div className="footer-nav">
              <h4>Connect</h4>
              <ul className="social-links">
                <li><a href="https://facebook.com" target="_blank" rel="noopener noreferrer">Facebook</a></li>
                <li><a href="https://twitter.com" target="_blank" rel="noopener noreferrer">Twitter</a></li>
                <li><a href="https://linkedin.com" target="_blank" rel="noopener noreferrer">LinkedIn</a></li>
                <li><a href="https://instagram.com" target="_blank" rel="noopener noreferrer">Instagram</a></li>
              </ul>
            </div>
          </div>
        </div>
        
        <div className="footer-middle">
          <div className="newsletter">
            <h4>Subscribe to our Newsletter</h4>
            <p>Stay updated with the latest in agricultural technology and AI advancements</p>
            <form className="newsletter-form">
              <input type="email" placeholder="Your email address" />
              <button type="submit">Subscribe</button>
            </form>
          </div>
        </div>
        
        <div className="footer-bottom">
          <div className="copyright">
            <p>&copy; {new Date().getFullYear()} Crop AI Dashboard. All rights reserved.</p>
          </div>
          
          <div className="footer-legal">
            <Link to="/terms">Terms & Conditions</Link>
            <Link to="/privacy">Privacy Policy</Link>
            <Link to="/cookies">Cookie Policy</Link>
          </div>
        </div>
      </div>
      
      <div className="disclaimer-banner">
        <p>⚠️ Our AI can make mistakes. Please verify results with an expert for critical agricultural decisions.</p>
      </div>
    </footer>
  );
};

export default EnhancedFooter;