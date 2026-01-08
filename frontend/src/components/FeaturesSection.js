// src/components/FeaturesSection.js
import React, { useEffect } from "react";
import { Link } from "react-router-dom";
import "../styles/FeaturesSection.css";

const FeaturesSection = () => {
  useEffect(() => {
    const handleScroll = () => {
      const elements = document.querySelectorAll('.feature-card, .feature-heading, .feature-text');
      
      elements.forEach(el => {
        const rect = el.getBoundingClientRect();
        const windowHeight = window.innerHeight;
        
        // Check if element is in viewport
        if (rect.top < windowHeight * 0.85) {
          el.classList.add('appear');
        }
      });
    };
    
    window.addEventListener('scroll', handleScroll);
    // Trigger once on mount to check for elements already in view
    handleScroll();
    
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);
  
  return (
    <section className="features-section">
      <div className="section-container">
        <div className="features-heading">
          <h2 className="feature-heading">Advanced Agricultural Analysis</h2>
          <p className="feature-text">
            Our AI-powered tools help farmers identify issues early and increase crop yield
          </p>
        </div>
        
        <div className="features-grid">
          <div className="feature-card">
            <div className="feature-icon">🔍</div>
            <h3>Precise Detection</h3>
            <p>AI models trained on thousands of crop images for accurate identification</p>
            <Link to="/crop-detection" className="feature-link">Learn more</Link>
          </div>
          
          <div className="feature-card">
            <div className="feature-icon">⚡</div>
            <h3>Real-time Analysis</h3>
            <p>Get instant disease detection results to take immediate action</p>
            <Link to="/disease-detection" className="feature-link">Learn more</Link>
          </div>
          
          <div className="feature-card">
            <div className="feature-icon">📊</div>
            <h3>Detailed Reports</h3>
            <p>Comprehensive analysis with prevention and treatment recommendations</p>
            <Link to="/analytics" className="feature-link">Learn more</Link>
          </div>
          
          <div className="feature-card">
            <div className="feature-icon">🌎</div>
            <h3>Region-specific</h3>
            <p>Specialized models trained for Iowa's unique agricultural conditions</p>
            <Link to="/iowa-crops" className="feature-link">Learn more</Link>
          </div>
        </div>
      </div>
    </section>
  );
};

export default FeaturesSection;