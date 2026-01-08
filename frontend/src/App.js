// src/App.js
import React, { useEffect, useState } from "react";
import { BrowserRouter as Router, Route, Routes } from "react-router-dom";
import Navbar from "./components/Navbar";
import EnhancedHome from "./pages/EnhancedHome";
import Dashboard from "./pages/Dashboard";
import CropDetection from "./pages/CropDetection";
import DiseaseDetection from "./pages/DiseaseDetection";
import AppleDiseaseDetection from "./pages/AppleDiseaseDetection";
import SoybeanDiseaseDetection from "./pages/SoybeanDiseaseDetection";
import CornDiseaseDetection from "./pages/CornDiseaseDetection";
import TomatoDiseaseDetection from "./pages/TomatoDiseaseDetection";
import CassavaDiseaseDetection from "./pages/CassavaDiseaseDetection";
import IowaSpecificCrops from "./pages/IowaSpecificCrops";
import Authors from "./pages/Authors";
import Preloader from "./components/Preloader";
import "./styles/App.css";

// Import Font Awesome for icons
import { library } from '@fortawesome/fontawesome-svg-core';
import { fab } from '@fortawesome/free-brands-svg-icons';
import { 
  faUser, faHeart, faSearch, faLeaf, 
  faBug, faAppleAlt, faChevronDown, faChevronUp 
} from '@fortawesome/free-solid-svg-icons';

// Add icons to library
library.add(
  fab, 
  faUser, 
  faHeart, 
  faSearch, 
  faLeaf, 
  faBug, 
  faAppleAlt, 
  faChevronDown, 
  faChevronUp
);

const App = () => {
  const [isLoading, setIsLoading] = useState(true);

  // Handle loading state
  useEffect(() => {
    // Simulate loading time and content preparation
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 2500);
    return () => clearTimeout(timer);
  }, []);

  // Animate elements when they enter the viewport
  useEffect(() => {
    const animateOnScroll = () => {
      const elements = document.querySelectorAll('.animate-on-scroll');
      
      elements.forEach(el => {
        const rect = el.getBoundingClientRect();
        const windowHeight = window.innerHeight;
        
        // Check if element is in viewport
        if (rect.top < windowHeight * 0.85) {
          el.classList.add('visible');
        }
      });
    };
    
    window.addEventListener('scroll', animateOnScroll);
    // Trigger once on mount to check for elements already in view
    animateOnScroll();
    
    return () => window.removeEventListener('scroll', animateOnScroll);
  }, []);

  return (
    <Router>
      {isLoading && <Preloader />}
      <div className="app-container">
        <Navbar />
        <div className="content">
          <Routes>
            <Route path="/" element={<EnhancedHome />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/crop-detection" element={<CropDetection />} />
            <Route path="/disease-detection" element={<DiseaseDetection />} />
            <Route path="/apple-disease" element={<AppleDiseaseDetection />} />
            <Route path="/soybean-disease" element={<SoybeanDiseaseDetection />} />
            <Route path="/iowa-crops" element={<IowaSpecificCrops />} />
            <Route path="/iowa-crops/corn" element={<CornDiseaseDetection />} />
            <Route path="/iowa-crops/tomato" element={<TomatoDiseaseDetection />} />
            <Route path="/iowa-crops/cassava" element={<CassavaDiseaseDetection />} />
            <Route path="/iowa-crops/corn" element={<CornDiseaseDetection />} />
            <Route path="/iowa-crops/tomato" element={<TomatoDiseaseDetection />} />
            <Route path="/iowa-crops/cassava" element={<CassavaDiseaseDetection />} />
            <Route path="/authors" element={<Authors />} />
          </Routes>
        </div>
      </div>
    </Router>
  );
};

export default App;