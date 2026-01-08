import React, { useEffect } from "react";
import EnhancedHero from "../components/EnhancedHero";
import FeaturesSection from "../components/FeaturesSection";
import TechnologySection from "../components/TechnologySection";
import ServicesSection from "../components/ServicesSection";
import EnhancedFooter from "../components/EnhancedFooter";
import "../styles/EnhancedHome.css";

const EnhancedHome = () => {
  useEffect(() => {
    window.scrollTo(0, 0);
  }, []);

  return (
    <div className="enhanced-home">
      <EnhancedHero />
      
      <div className="home-mission">
        <div className="mission-container">
          <h2 className="animate-on-scroll">
            Crop AI Dashboard stemmed from a powerful ambition: to revolutionize 
            crop management and make agricultural technology more accessible to everyone.
          </h2>
          
          <p className="animate-on-scroll">
            Pioneers in agricultural AI, we combined computer vision and deep learning 
            to help you monitor crop health like never before.
          </p>
          
          <p className="animate-on-scroll highlight">
            The era of AI-powered farming is here.
          </p>
        </div>
      </div>
      
      <FeaturesSection />
      <TechnologySection />
      <ServicesSection />
      <EnhancedFooter />
    </div>
  );
};

export default EnhancedHome;