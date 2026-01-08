// src/components/TechnologySection.js
import React, { useEffect, useRef } from "react";
import { Link } from "react-router-dom";
import "../styles/TechnologySection.css";

const TechnologySection = () => {
  const sectionRef = useRef(null);
  const textRef = useRef(null);
  const imageRef = useRef(null);

  useEffect(() => {
    const handleScroll = () => {
      if (!sectionRef.current) return;
      
      const scrollPosition = window.scrollY;
      const sectionTop = sectionRef.current.offsetTop;
      const sectionHeight = sectionRef.current.offsetHeight;
      const windowHeight = window.innerHeight;
      
      // Check if section is in view
      if (scrollPosition + windowHeight > sectionTop && scrollPosition < sectionTop + sectionHeight) {
        // Calculate how far through the section we've scrolled
        const scrollPercentage = (scrollPosition + windowHeight - sectionTop) / (sectionHeight + windowHeight);
        
        // Apply parallax effect to image
        if (imageRef.current) {
          const translateY = Math.min(scrollPercentage * 100, 30);
          imageRef.current.style.transform = `translateY(-${translateY}px)`;
        }
        
        // Apply text fade-in effect
        if (textRef.current) {
          textRef.current.style.opacity = Math.min(scrollPercentage * 2, 1);
          textRef.current.style.transform = `translateY(${Math.max(100 - scrollPercentage * 200, 0)}px)`;
        }
      }
    };
    
    window.addEventListener('scroll', handleScroll);
    // Call once on mount to set initial positions
    handleScroll();
    
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  return (
    <section className="technology-section" ref={sectionRef}>
      <div className="tech-background"></div>
      <div className="tech-content">
        <div className="tech-text-container" ref={textRef}>
          <h2>Advanced AI for Agriculture</h2>
          <p className="tech-subtitle">
            Cutting-edge machine learning models trained on thousands of crop images
          </p>
          <div className="tech-description">
            <p>
              Our AI platform combines computer vision and deep learning to identify crop types
              and detect diseases with exceptional accuracy. Trained on diverse datasets from
              Iowa farms, our models understand the specific challenges of local agriculture.
            </p>
            <p>
              From early disease detection to yield prediction, our system provides actionable
              insights that help farmers make informed decisions and improve crop management.
            </p>
          </div>
          <Link to="/technology" className="tech-button">
            Explore our technology
          </Link>
        </div>
        
        <div className="tech-image-container">
          <div className="tech-image" ref={imageRef}>
            <img src="/images/ai-technology.jpg" alt="AI Crop Analysis" />
          </div>
        </div>
      </div>
      
      <div className="tech-stats">
        <div className="stat-item">
          <div className="stat-number">90%</div>
          <div className="stat-label">Detection Accuracy</div>
        </div>
        <div className="stat-item">
          <div className="stat-number">20+</div>
          <div className="stat-label">Crop Varieties</div>
        </div>
        <div className="stat-item">
          <div className="stat-number">80+</div>
          <div className="stat-label">Disease Types</div>
        </div>
        <div className="stat-item">
          <div className="stat-number">1+</div>
          <div className="stat-label">Iowa Farms Served</div>
        </div>
      </div>
    </section>
  );
};

export default TechnologySection;