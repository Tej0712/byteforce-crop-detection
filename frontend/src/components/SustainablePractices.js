import React, { useState, useEffect } from 'react';
// Remove unused import
// import { API_BASE_URL } from '../config';
import './SustainablePractices.css';

const SustainablePractices = ({ predictionResult }) => {
  const [loading, setLoading] = useState(true);
  const [recommendations, setRecommendations] = useState([]);
  const [currentPractices, setCurrentPractices] = useState([]);
  const [availablePractices, setAvailablePractices] = useState([]);
  const [error, setError] = useState(null);
  const [selectedRecommendation, setSelectedRecommendation] = useState(null);

  // Fetch sustainable practice recommendations
  useEffect(() => {
    if (!predictionResult) return;

    const fetchRecommendations = async () => {
      try {
        setLoading(true);

        // In a real app, make API call:
        // const response = await fetch(`${API_BASE_URL}/api/sustainable/recommendations`, {
        //   method: 'POST',
        //   headers: {
        //     'Content-Type': 'application/json',
        //   },
        //   body: JSON.stringify({
        //     crop_type: predictionResult.crop_type,
        //     soil_erosion_risk: "medium",
        //     disease_present: true,
        //     current_practices: currentPractices
        //   })
        // });
        // const data = await response.json();
        
        // Mock data for demo
        setTimeout(() => {
          const mockData = {
            recommendations: [
              {
                id: "crop_rotation",
                name: "Crop Rotation",
                description: "Practice of growing different crops in the same area across growing seasons",
                benefits: [
                  "Improves soil structure",
                  "Reduces pest and disease pressure",
                  "Increases nutrient availability",
                  "Disrupts pest and weed cycles"
                ],
                implementation: "Plan a 3-5 year crop rotation sequence considering farm goals and market demands.",
                timeframe: "Begin transition with next planting season.",
                cost_estimate: "Low (Primarily planning costs)",
                resources: [
                  "ATTRA Crop Rotation Planning Manual",
                  "Cornell University Crop Rotation Guide"
                ],
                priority: 1,
                crop_specific: ["Legumes", "Brassicas"]
              },
              {
                id: "cover_crops",
                name: "Cover Crops",
                description: "Plants grown to cover the soil rather than for harvest",
                benefits: [
                  "Reduces soil erosion",
                  "Improves soil health",
                  "Suppresses weeds",
                  "Increases biodiversity"
                ],
                implementation: "Plant cover crops immediately after harvest or interseed during late growing season.",
                timeframe: "Plant 4-8 weeks before first frost for winter cover crops.",
                cost_estimate: "Low to Medium (Seed costs: $20-50 per acre)",
                resources: [
                  "USDA Cover Crop Chart",
                  "Sustainable Agriculture Research & Education (SARE) Cover Crop Guide"
                ],
                priority: 1,
                crop_specific: ["Clover", "Vetch", "Winter Rye"]
              },
              {
                id: "conservation_tillage",
                name: "Conservation Tillage",
                description: "Reduced or no-till approaches that leave crop residue on the soil surface",
                benefits: [
                  "Minimizes soil erosion",
                  "Preserves soil moisture",
                  "Reduces fuel and labor costs",
                  "Improves soil organic matter"
                ],
                implementation: "Transition gradually from conventional tillage to reduced tillage to no-till.",
                timeframe: "1-3 year transition period recommended.",
                cost_estimate: "Medium initially (Equipment modifications: $5,000-15,000), Low long-term",
                resources: [
                  "NRCS Conservation Tillage Guide",
                  "No-Till Farmer Resources"
                ],
                priority: 2
              }
            ]
          };
          
          // Also fetch available practices
          setAvailablePractices([
            { id: "cover_crops", name: "Cover Crops" },
            { id: "crop_rotation", name: "Crop Rotation" },
            { id: "conservation_tillage", name: "Conservation Tillage" },
            { id: "integrated_pest_management", name: "Integrated Pest Management" },
            { id: "buffer_strips", name: "Buffer Strips" }
          ]);
          
          setRecommendations(mockData.recommendations);
          setLoading(false);
        }, 1000);

      } catch (err) {
        console.error("Error fetching sustainable recommendations:", err);
        setError("Failed to load sustainable practice recommendations.");
        setLoading(false);
      }
    };

    fetchRecommendations();
  }, [predictionResult, currentPractices]);

  // Handle adding a practice to current practices
  const handleAddPractice = (practice) => {
    if (!currentPractices.includes(practice.id)) {
      setCurrentPractices([...currentPractices, practice.id]);
    }
  };

  // Handle removing a practice from current practices
  const handleRemovePractice = (practiceId) => {
    setCurrentPractices(currentPractices.filter(id => id !== practiceId));
  };

  // Show recommendation details
  const showRecommendationDetails = (recommendation) => {
    setSelectedRecommendation(recommendation);
  };

  // Close recommendation details modal
  const closeRecommendationDetails = () => {
    setSelectedRecommendation(null);
  };

  // Get practice name by ID
  const getPracticeName = (practiceId) => {
    const practice = availablePractices.find(p => p.id === practiceId);
    return practice ? practice.name : practiceId;
  };

  if (loading) {
    return <div className="sustainable-loading">Loading sustainable practices recommendations...</div>;
  }

  if (error) {
    return <div className="sustainable-error">{error}</div>;
  }

  return (
    <div className="sustainable-practices-container">
      <h2>Sustainable Farming Practices</h2>
      
      {/* Current practices section */}
      <div className="current-practices-section">
        <h3>Your Current Practices</h3>
        {currentPractices.length > 0 ? (
          <div className="current-practices-list">
            {currentPractices.map(practiceId => (
              <div key={practiceId} className="current-practice-badge">
                <span>{getPracticeName(practiceId)}</span>
                <button 
                  className="remove-practice-btn"
                  onClick={() => handleRemovePractice(practiceId)}
                >
                  ✕
                </button>
              </div>
            ))}
          </div>
        ) : (
          <p className="no-practices-message">
            No practices selected. Add practices to get personalized recommendations.
          </p>
        )}
        
        <details className="add-practice-dropdown">
          <summary>Add a practice</summary>
          <div className="practice-options">
            {availablePractices.map(practice => (
              <div 
                key={practice.id} 
                className={`practice-option ${currentPractices.includes(practice.id) ? 'disabled' : ''}`}
                onClick={() => !currentPractices.includes(practice.id) && handleAddPractice(practice)}
              >
                {practice.name}
              </div>
            ))}
          </div>
        </details>
      </div>
      
      {/* Recommendations section */}
      <div className="recommendations-section">
        <h3>Recommended Practices for {predictionResult?.crop_type || "Your Crop"}</h3>
        {recommendations.length > 0 ? (
          <div className="recommendations-list">
            {recommendations.map(recommendation => (
              <div 
                key={recommendation.id} 
                className="recommendation-card"
                onClick={() => showRecommendationDetails(recommendation)}
              >
                <h4>{recommendation.name}</h4>
                <p>{recommendation.description}</p>
                <div className="recommendation-benefits">
                  <strong>Benefits:</strong>
                  <ul>
                    {recommendation.benefits.slice(0, 2).map((benefit, index) => (
                      <li key={index}>{benefit}</li>
                    ))}
                    {recommendation.benefits.length > 2 && (
                      <li>+{recommendation.benefits.length - 2} more...</li>
                    )}
                  </ul>
                </div>
                <div className="recommendation-meta">
                  <span className="recommendation-cost">{recommendation.cost_estimate}</span>
                  <span className="recommendation-timeframe">{recommendation.timeframe}</span>
                </div>
                <button className="view-details-btn">View Details</button>
              </div>
            ))}
          </div>
        ) : (
          <p className="no-recommendations-message">
            No additional recommendations available. You're already implementing best practices!
          </p>
        )}
      </div>
      
      {/* Recommendation details modal */}
      {selectedRecommendation && (
        <div className="recommendation-modal-overlay" onClick={closeRecommendationDetails}>
          <div className="recommendation-modal" onClick={e => e.stopPropagation()}>
            <button className="close-modal-btn" onClick={closeRecommendationDetails}>✕</button>
            <h3>{selectedRecommendation.name}</h3>
            <p className="recommendation-description">{selectedRecommendation.description}</p>
            
            <div className="recommendation-detail-section">
              <h4>Benefits</h4>
              <ul className="benefits-list">
                {selectedRecommendation.benefits.map((benefit, index) => (
                  <li key={index}>{benefit}</li>
                ))}
              </ul>
            </div>
            
            {selectedRecommendation.crop_specific && (
              <div className="recommendation-detail-section">
                <h4>Recommended for {predictionResult?.crop_type || "Your Crop"}</h4>
                <div className="crop-specific-options">
                  {selectedRecommendation.crop_specific.map((option, index) => (
                    <span key={index} className="crop-option">{option}</span>
                  ))}
                </div>
              </div>
            )}
            
            <div className="recommendation-detail-section">
              <h4>Implementation</h4>
              <p>{selectedRecommendation.implementation}</p>
              <p className="timeframe-text"><strong>Timeframe:</strong> {selectedRecommendation.timeframe}</p>
              <p className="cost-text"><strong>Cost Estimate:</strong> {selectedRecommendation.cost_estimate}</p>
            </div>
            
            <div className="recommendation-detail-section">
              <h4>Resources</h4>
              <ul className="resources-list">
                {selectedRecommendation.resources.map((resource, index) => (
                  <li key={index}>{resource}</li>
                ))}
              </ul>
            </div>
            
            <div className="modal-actions">
              <button 
                className="add-practice-btn"
                onClick={() => {
                  handleAddPractice(selectedRecommendation);
                  closeRecommendationDetails();
                }}
                disabled={currentPractices.includes(selectedRecommendation.id)}
              >
                {currentPractices.includes(selectedRecommendation.id) 
                  ? 'Already Added' 
                  : 'Add to My Practices'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default SustainablePractices;