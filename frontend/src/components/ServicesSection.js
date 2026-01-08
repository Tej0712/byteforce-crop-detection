import React, { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import "../styles/ServicesSection.css";

const ServicesSection = () => {
  const [activeService, setActiveService] = useState(0);
  const [animating, setAnimating] = useState(false);
  
  const services = [
    {
      id: "crop-detection",
      title: "Crop Detection",
      subtitle: "Identify different crop types from images",
      description: "Our AI image recognition technology can identify various crop types with high accuracy. Simply upload an image of your field or plants, and our system will tell you what crops are shown.",
      features: ["Fast identification", "50+ crop varieties", "High-resolution image support", "Mobile-friendly"],
      image: "/images/crop-detection-service.jpg",
      link: "/crop-detection"
    },
    {
      id: "disease-detection",
      title: "Disease Detection",
      subtitle: "Detect and diagnose crop diseases early",
      description: "Early detection of crop diseases is critical for preventing widespread damage. Our disease detection system identifies common and rare crop diseases, providing treatment recommendations and prevention tips.",
      features: ["30+ disease types", "Treatment recommendations", "Prevention strategies", "Disease progression tracking"],
      image: "/images/disease-detection-service.jpg",
      link: "/disease-detection"
    },
    {
      id: "iowa-crops",
      title: "Iowa Specific Crops",
      subtitle: "Specialized detection for Iowa's agriculture",
      description: "Our models are specifically trained on Iowa's unique agricultural conditions. Get specialized insights for corn, soybeans, apples, and other crops commonly grown in Iowa.",
      features: ["Iowa-specific training data", "Local climate considerations", "Regional disease patterns", "Iowa farming practices integration"],
      image: "/images/iowa-crops-service.jpg",
      link: "/iowa-crops"
    }
  ];
  
  // Auto-rotate services
  useEffect(() => {
    const interval = setInterval(() => {
      setAnimating(true);
      setTimeout(() => {
        setActiveService((current) => (current + 1) % services.length);
        setAnimating(false);
      }, 500);
    }, 8000);
    
    return () => clearInterval(interval);
  }, [services.length]);
  
  // Handle service selection
  const handleServiceSelect = (index) => {
    if (index === activeService) return;
    
    setAnimating(true);
    setTimeout(() => {
      setActiveService(index);
      setAnimating(false);
    }, 500);
  };

  return (
    <section className="services-section">
      <div className="services-container">
        <div className="services-header">
          <h2>Our Services</h2>
          <p>Comprehensive AI-powered tools for modern agriculture</p>
        </div>
        
        <div className="services-tabs">
          {services.map((service, index) => (
            <button
              key={service.id}
              className={`service-tab ${index === activeService ? 'active' : ''}`}
              onClick={() => handleServiceSelect(index)}
            >
              {service.title}
            </button>
          ))}
        </div>
        
        <div className={`service-content ${animating ? 'fade-out' : 'fade-in'}`}>
          <div className="service-text">
            <h3>{services[activeService].title}</h3>
            <h4>{services[activeService].subtitle}</h4>
            <p className="service-description">{services[activeService].description}</p>
            
            <ul className="service-features">
              {services[activeService].features.map((feature, index) => (
                <li key={index}>{feature}</li>
              ))}
            </ul>
            
            <Link to={services[activeService].link} className="service-button">
              Try {services[activeService].title}
            </Link>
          </div>
          
          <div className="service-image">
            <img 
              src={services[activeService].image} 
              alt={services[activeService].title} 
            />
          </div>
        </div>
      </div>
    </section>
  );
};

export default ServicesSection;