import React, { useState } from "react";
import "../styles/PredictionResult.css";

const PredictionResult = ({ result }) => {
  const [activeTab, setActiveTab] = useState("overview");
  const [selectedPlant, setSelectedPlant] = useState(null);
  
  if (!result) return null;

  // Function to determine confidence level for display
  const confidenceLevel = (confidence) => {
    if (confidence >= 0.9) return "Very High";
    if (confidence >= 0.7) return "High";
    if (confidence >= 0.5) return "Moderate";
    return "Low";
  };

  // Function to get confidence bar color
  const confidenceColor = (confidence) => {
    if (confidence >= 0.9) return "#28a745"; // Green
    if (confidence >= 0.7) return "#5cb85c"; // Light green
    if (confidence >= 0.5) return "#ffc107"; // Yellow
    return "#dc3545"; // Red
  };

  // Extract image analysis if available
  const imageAnalysis = result.imageAnalysis || {};
  
  // Extract suggested categories if available
  const suggestedCategories = result.suggestedCategories || [];
  
  // Extract plant suggestions if available
  const plantSuggestions = result.plantSuggestions || [];
  
  // Extract plant information if available
  const plantInfo = selectedPlant || result.plantInfo || {};
  
  // Extract treatment details if available
  const treatmentDetails = result.treatmentDetails || {};
  const preventionTips = treatmentDetails.prevention || [];
  
  // Handle plant selection from suggestions
  const handlePlantSelect = (plant) => {
    setSelectedPlant(plant);
    setActiveTab("overview");
  };

  return (
    <div className="prediction-result">
      <h2>Analysis Results</h2>
      
      <div className="result-card">
        <div className="result-header">
          <h3>{selectedPlant?.common_name || result.disease || "Plant Analysis"}</h3>
          <div className="confidence-badge" style={{backgroundColor: confidenceColor(result.confidence)}}>
            {(result.confidence * 100).toFixed(1)}% 
          </div>
        </div>
        
        <div className="confidence-container">
          <div className="confidence-label">Confidence: {confidenceLevel(result.confidence)}</div>
          <div className="confidence-bar-bg">
            <div 
              className="confidence-bar-fill" 
              style={{
                width: `${result.confidence * 100}%`,
                backgroundColor: confidenceColor(result.confidence)
              }}
            ></div>
          </div>
        </div>
        
        {/* Message from API if available */}
        {result.message && (
          <div className="result-message">
            <p>{result.message}</p>
          </div>
        )}
        
        {/* Plant suggestions if available */}
        {plantSuggestions.length > 0 && !selectedPlant && (
          <div className="plant-suggestions">
            <h4>Possible Plant Matches</h4>
            <p>Based on image analysis, these are the most likely matches:</p>
            <div className="suggestions-grid">
              {plantSuggestions.map((plant, index) => (
                <div 
                  key={index} 
                  className="suggestion-item"
                  onClick={() => handlePlantSelect(plant)}
                >
                  {plant.default_image && (
                    <img 
                      src={plant.default_image.thumbnail || plant.default_image.small_url} 
                      alt={plant.common_name}
                      className="suggestion-image"
                    />
                  )}
                  <div className="suggestion-name">{plant.common_name}</div>
                  <button className="select-btn">Select</button>
                </div>
              ))}
            </div>
          </div>
        )}
        
        {/* Tabs */}
        <div className="result-tabs">
          <button 
            className={`tab-button ${activeTab === 'overview' ? 'active' : ''}`}
            onClick={() => setActiveTab('overview')}
          >
            Overview
          </button>
          <button 
            className={`tab-button ${activeTab === 'analysis' ? 'active' : ''}`}
            onClick={() => setActiveTab('analysis')}
          >
            Image Analysis
          </button>
          {Object.keys(plantInfo).length > 0 && (
            <button 
              className={`tab-button ${activeTab === 'details' ? 'active' : ''}`}
              onClick={() => setActiveTab('details')}
            >
              Plant Details
            </button>
          )}
          {(treatmentDetails.treatment || result.treatment) && (
            <button 
              className={`tab-button ${activeTab === 'treatment' ? 'active' : ''}`}
              onClick={() => setActiveTab('treatment')}
            >
              Care Tips
            </button>
          )}
        </div>
        
        <div className="tab-content">
          {activeTab === 'overview' && (
            <div className="tab-pane">
              <div className="result-section">
                <h4>Description</h4>
                <p>{result.description || "No description available."}</p>
              </div>
              
              {/* Show suggested categories if available */}
              {suggestedCategories.length > 0 && (
                <div className="categories-section">
                  <h4>Plant Categories</h4>
                  <div className="categories-list">
                    {suggestedCategories.map((category, index) => (
                      <span key={index} className="category-tag">{category}</span>
                    ))}
                  </div>
                </div>
              )}
              
              {/* Plant image if available */}
              {plantInfo.default_image && (
                <div className="plant-image-container">
                  <img 
                    src={plantInfo.default_image.medium_url || plantInfo.default_image.small_url}
                    alt={plantInfo.common_name || result.disease}
                    className="plant-image"
                  />
                  <p className="image-caption">Image of {plantInfo.common_name || result.disease}</p>
                </div>
              )}
              
              {/* Scientific name if available */}
              {plantInfo.scientific_name && plantInfo.scientific_name.length > 0 && (
                <div className="scientific-name">
                  <p><strong>Scientific Name:</strong> <em>{plantInfo.scientific_name[0]}</em></p>
                </div>
              )}
            </div>
          )}
          
          {activeTab === 'analysis' && (
            <div className="tab-pane">
              <div className="analysis-section">
                <h4>Image Analysis Results</h4>
                <p>Our AI analyzed the visual characteristics of your plant:</p>
                
                <div className="analysis-grid">
                  {Object.entries(imageAnalysis).map(([key, value], index) => {
                    // Skip complex nested objects or arrays
                    if (typeof value === 'object') return null;
                    
                    // Format the key for display
                    const formattedKey = key
                      .replace(/_/g, ' ')
                      .split(' ')
                      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
                      .join(' ');
                    
                    // Format the value based on its type
                    let formattedValue = value;
                    if (typeof value === 'number') {
                      // Round to 2 decimal places if it's a percentage
                      if (key.includes('percentage')) {
                        formattedValue = `${value.toFixed(2)}%`;
                      } else {
                        formattedValue = value.toFixed(2);
                      }
                    }
                    
                    return (
                      <div key={index} className="analysis-item">
                        <span className="analysis-key">{formattedKey}:</span>
                        <span className="analysis-value">{formattedValue}</span>
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>
          )}
          
          {activeTab === 'details' && Object.keys(plantInfo).length > 0 && (
            <div className="tab-pane">
              <div className="plant-details">
                {/* Other Names */}
                {plantInfo.other_name && plantInfo.other_name.length > 0 && (
                  <div className="detail-item">
                    <h4>Other Names</h4>
                    <p>{plantInfo.other_name.join(", ")}</p>
                  </div>
                )}
                
                {/* Cycle */}
                {plantInfo.cycle && (
                  <div className="detail-item">
                    <h4>Plant Cycle</h4>
                    <p>{plantInfo.cycle}</p>
                  </div>
                )}
                
                {/* Watering */}
                {plantInfo.watering && (
                  <div className="detail-item">
                    <h4>Watering Needs</h4>
                    <p>{plantInfo.watering}</p>
                  </div>
                )}
                
                {/* Sunlight */}
                {plantInfo.sunlight && plantInfo.sunlight.length > 0 && (
                  <div className="detail-item">
                    <h4>Sunlight Requirements</h4>
                    <p>{plantInfo.sunlight.join(", ")}</p>
                  </div>
                )}
                
                {/* Care Level */}
                {plantInfo.care_level && (
                  <div className="detail-item">
                    <h4>Care Level</h4>
                    <p>{plantInfo.care_level}</p>
                  </div>
                )}
                
                {/* Growth Rate */}
                {plantInfo.growth_rate && (
                  <div className="detail-item">
                    <h4>Growth Rate</h4>
                    <p>{plantInfo.growth_rate}</p>
                  </div>
                )}
              </div>
            </div>
          )}
          
          {activeTab === 'treatment' && (
            <div className="tab-pane">
              <div className="result-section">
                <h4>Care Instructions</h4>
                <p>{result.treatment || "No specific care information available."}</p>
              </div>
              
              {preventionTips.length > 0 && (
                <div className="result-section">
                  <h4>Maintenance Tips</h4>
                  <ul className="prevention-list">
                    {preventionTips.map((tip, index) => (
                      <li key={index}>{tip}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default PredictionResult;