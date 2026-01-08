// src/components/EnhancedHero.js
import React, { useState, useEffect, useRef } from "react";
import { Link } from "react-router-dom";
import "../styles/EnhancedHero.css";

const EnhancedHero = () => {
  const [activeSlide, setActiveSlide] = useState(0);
  const [loaded, setLoaded] = useState(false);
  const heroRef = useRef(null);

  // Hero slide data
  const slides = [
    {
      title: "Crop Detection",
      subtitle: "Identify different crop types from images",
      description: "Our advanced AI recognizes various crops with high accuracy",
      buttonText: "Try Detection",
      buttonLink: "/crop-detection",
      backgroundImage: "url('/images/hero-crop-detection.jpg')"
    },
    {
      title: "Disease Detection",
      subtitle: "Detect diseases in your crops",
      description: "Early detection leads to better crop management and higher yields",
      buttonText: "Analyze Now",
      buttonLink: "/disease-detection",
      backgroundImage: "url('/images/hero-disease-detection.jpg')"
    },
    {
      title: "Iowa Specific Crops",
      subtitle: "Specialized detection for Iowa's most important crops",
      description: "Solutions tailored specifically for Iowa farmers",
      buttonText: "Explore",
      buttonLink: "/iowa-crops",
      backgroundImage: "url('/images/hero-iowa-crops.jpg')"
    }
  ];

  // Fix viewport issues
  const fixHeroHeight = () => {
    if (heroRef.current) {
      // Set the precise viewport height
      const vh = window.innerHeight;
      heroRef.current.style.height = `${vh}px`;
      
      // Make sure hero extends full width
      document.body.style.overflowX = 'hidden';
    }
  };

  // Auto-advance slides
  useEffect(() => {
    setLoaded(true);
    
    const interval = setInterval(() => {
      setActiveSlide((current) => (current + 1) % slides.length);
    }, 6000);
    
    return () => clearInterval(interval);
  }, [slides.length]);

  // Fix height and width issues
  useEffect(() => {
    // Initial fix
    fixHeroHeight();
    
    // Run on resize for responsiveness
    window.addEventListener('resize', fixHeroHeight);
    
    // Run once more after a short delay to ensure all content is loaded
    const timeout = setTimeout(fixHeroHeight, 500);
    
    return () => {
      window.removeEventListener('resize', fixHeroHeight);
      clearTimeout(timeout);
    };
  }, []);

  return (
    <div className="enhanced-hero" ref={heroRef}>
      {slides.map((slide, index) => (
        <div 
          key={index}
          className={`hero-slide ${index === activeSlide ? 'active' : ''}`}
          style={{ backgroundImage: slide.backgroundImage }}
        >
          <div className="hero-content">
            <div className={`hero-text ${loaded ? 'animate' : ''}`}>
              <h1>{slide.title}</h1>
              <h2>{slide.subtitle}</h2>
              <p>{slide.description}</p>
              <Link to={slide.buttonLink} className="hero-button">
                {slide.buttonText}
              </Link>
            </div>
          </div>
        </div>
      ))}

      <div className="slide-indicators">
        {slides.map((_, index) => (
          <button
            key={index}
            className={`indicator ${index === activeSlide ? 'active' : ''}`}
            onClick={() => setActiveSlide(index)}
          />
        ))}
      </div>

      <div className="scroll-indicator">
        <span>Scroll to discover</span>
        <div className="scroll-arrow">↓</div>
      </div>
    </div>
  );
};

export default EnhancedHero;