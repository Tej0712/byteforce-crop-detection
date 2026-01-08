import React, { useState, useEffect } from "react";
import "../styles/Preloader.css";

const Preloader = () => {
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Simulate loading time and fade out preloader
    const timer = setTimeout(() => {
      setLoading(false);
    }, 2000);

    return () => clearTimeout(timer);
  }, []);

  if (!loading) return null;

  return (
    <div className={`preloader ${loading ? 'active' : 'fade-out'}`}>
      <div className="preloader-content">
        <div className="loader-icon">🌿</div>
        <div className="loader-spinner"></div>
        <div className="loader-text">
          <span>C</span>
          <span>r</span>
          <span>o</span>
          <span>p</span>
          <span> </span>
          <span>A</span>
          <span>I</span>
          <span> </span>
          <span>D</span>
          <span>a</span>
          <span>s</span>
          <span>h</span>
          <span>b</span>
          <span>o</span>
          <span>a</span>
          <span>r</span>
          <span>d</span>
        </div>
      </div>
    </div>
  );
};

export default Preloader;