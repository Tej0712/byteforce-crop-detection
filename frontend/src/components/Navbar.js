import React, { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import "../styles/Navbar.css";

const EnhancedNavbar = () => {
  const [scrolled, setScrolled] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);

  // Handle scroll event to change navbar appearance
  useEffect(() => {
    const handleScroll = () => {
      if (window.scrollY > 50) {
        setScrolled(true);
      } else {
        setScrolled(false);
      }
    };

    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  // Close menu when clicking a link
  const handleLinkClick = () => {
    setMenuOpen(false);
  };

  return (
    <nav className={`enhanced-navbar ${scrolled ? "scrolled" : ""} ${menuOpen ? "menu-open" : ""}`}>
      <div className="navbar-container">
        <div className="navbar-logo">
          <Link to="/" onClick={handleLinkClick}>
            🌿 <span>Crop AI Dashboard</span>
          </Link>
        </div>
        
        <div className="menu-toggle" onClick={() => setMenuOpen(!menuOpen)}>
          <span></span>
          <span></span>
          <span></span>
        </div>
        
        <ul className="navbar-links">
          <li>
            <Link to="/" onClick={handleLinkClick}>Home</Link>
          </li>
          <li>
            <Link to="/crop-detection" onClick={handleLinkClick}>Crop Detection</Link>
          </li>
          <li>
            <Link to="/disease-detection" onClick={handleLinkClick}>Disease Detection</Link>
          </li>
          <li>
            <Link to="/iowa-crops" onClick={handleLinkClick}>Iowa Crops</Link>
          </li>
        </ul>
        
        <div className="language-selector">
          EN
        </div>
      </div>
    </nav>
  );
};

export default EnhancedNavbar;