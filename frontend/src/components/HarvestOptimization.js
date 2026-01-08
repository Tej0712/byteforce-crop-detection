import React, { useState, useEffect } from 'react';
// Remove unused import
// import { API_BASE_URL } from '../config';
import './HarvestOptimization.css';

const HarvestOptimization = ({ predictionResult }) => {
  const [loading, setLoading] = useState(true);
  const [maturityData, setMaturityData] = useState(null);
  const [harvestReadiness, setHarvestReadiness] = useState(null);
  const [harvestParameters, setHarvestParameters] = useState(null);
  const [error, setError] = useState(null);
  const [moistureContent, setMoistureContent] = useState('');
  const [plantingDate, setPlantingDate] = useState('');
  const [floweringDate, setFloweringDate] = useState('');
  const [mockImageAnalysisData, setMockImageAnalysisData] = useState(null);
  
  // Ensure we have a valid crop_type, or use a default
  const cropType = predictionResult?.crop_type || "Sorghum";

  // Fetch harvest parameters for the crop
  useEffect(() => {
    const fetchHarvestParameters = async () => {
      try {
        setLoading(true);
        
        // Mock data for demo
        setTimeout(() => {
          const mockData = {
            crop_type: cropType,
            parameters: {
              optimal_moisture: {
                min: 18.0,
                max: 20.0
              },
              grain_color_indicators: [
                "Medium brown indicates early maturity",
                "Dark brown or black indicates optimal maturity",
                "Black with some grain shattering indicates over-maturity"
              ],
              visual_indicators: [
                "Black layer formation at base of kernels indicates physiological maturity",
                "Majority of leaves turning yellow to brown",
                "Seeds are hard and difficult to dent with thumbnail"
              ],
              harvesting_notes: [
                "Harvest when grain moisture content is between 18-20% for optimal quality",
                "Can be harvested at 25% moisture but will require artificial drying",
                "Delaying harvest below 15% moisture can increase risk of shattering losses"
              ],
              weather_considerations: [
                "Avoid harvesting during wet conditions to prevent mold development",
                "Hot, dry conditions can accelerate dry-down but increase risk of shattering",
                "Heavy dews can temporarily increase grain moisture, aim for harvesting later in day"
              ]
            }
          };
          
          setHarvestParameters(mockData.parameters);
          setLoading(false);
        }, 1000);
        
      } catch (err) {
        console.error('Error fetching harvest parameters:', err);
        setError('Failed to load harvest information.');
        setLoading(false);
      }
    };
    
    fetchHarvestParameters();
  }, [cropType]);
  
  // Handle form submission to analyze maturity
  const handleAnalyzeMaturity = async (e) => {
    e.preventDefault();
    
    try {
      setLoading(true);
      
      // Create request payload - commented out to avoid ESLint warning
      // const payload = {
      //   crop_type: cropType,
      //   moisture_content: moistureContent ? parseFloat(moistureContent) : undefined,
      //   planting_date: plantingDate || undefined,
      //   flowering_date: floweringDate || undefined,
      //   visual_indicators: mockImageAnalysisData?.detected_indicators
      // };
      
      // Mock response for demo
      setTimeout(() => {
        const mockData = {
          crop_type: cropType,
          maturity_stage: mockImageAnalysisData?.estimated_maturity_stage || "early",
          harvest_parameters: {
            optimal_moisture: harvestParameters.optimal_moisture,
            current_moisture: moistureContent ? parseFloat(moistureContent) : 
                              mockImageAnalysisData?.estimated_moisture_content || null
          },
          visual_indicators: harvestParameters.visual_indicators,
          harvesting_notes: harvestParameters.harvesting_notes,
          weather_considerations: harvestParameters.weather_considerations,
          recommendations: [
            `Based on the analysis, your ${cropType} crop is at ${mockImageAnalysisData?.estimated_maturity_stage || "early"} maturity stage.`,
            moistureContent ? `Current moisture content (${moistureContent}%) is ${
              parseFloat(moistureContent) > harvestParameters.optimal_moisture.max ? "above" :
              parseFloat(moistureContent) < harvestParameters.optimal_moisture.min ? "below" : "within"
            } optimal range (${harvestParameters.optimal_moisture.min}%–${harvestParameters.optimal_moisture.max}%).` : "",
            "Begin preparing harvest equipment.",
            "Monitor weather forecasts for optimal harvest window.",
            "Weather considerations:",
            "• Avoid harvesting during wet conditions to prevent mold development",
            "• Hot, dry conditions can accelerate dry-down but increase risk of shattering"
          ].filter(r => r !== "")
        };
        
        // Add days to harvest if planting date is provided
        if (plantingDate) {
          const plantDate = new Date(plantingDate);
          const today = new Date();
          const daysSincePlanting = Math.floor((today - plantDate) / (1000 * 60 * 60 * 24));
          const totalDays = 90; // Mock value for total growing days
          const estimatedDaysToHarvest = Math.max(0, totalDays - daysSincePlanting);
          
          mockData.days_to_harvest = estimatedDaysToHarvest;
          mockData.harvest_window = {
            start: new Date(plantDate.getTime() + (totalDays - 14) * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
            optimal: new Date(plantDate.getTime() + totalDays * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
            end: new Date(plantDate.getTime() + (totalDays + 14) * 24 * 60 * 60 * 1000).toISOString().split('T')[0]
          };
        }
        
        setMaturityData(mockData);
        
        // Also evaluate harvest readiness
        evaluateHarvestReadiness(mockData.maturity_stage);
        
        setLoading(false);
      }, 1000);
      
    } catch (err) {
      console.error('Error analyzing maturity:', err);
      setError('Failed to analyze crop maturity.');
      setLoading(false);
    }
  };
  
  // Secondary API call to evaluate harvest readiness
  const evaluateHarvestReadiness = async (maturityStage) => {
    try {
      // Create request payload - commented out to avoid ESLint warning
      // const payload = {
      //   crop_type: cropType,
      //   maturity_stage: maturityStage,
      //   moisture_content: moistureContent ? parseFloat(moistureContent) : 
      //                     mockImageAnalysisData?.estimated_moisture_content,
      //   location: {
      //     latitude: 41.8781, // Default location (Chicago) for demo
      //     longitude: -87.6298
      //   }
      // };
      
      // Mock response for demo
      const mockData = {
        crop_type: cropType,
        readiness_score: maturityStage === "optimal" ? 85 : 
                         maturityStage === "early" ? 45 :
                         maturityStage === "late" ? 65 : 30,
        readiness_level: maturityStage === "optimal" ? "Optimal" : 
                         maturityStage === "early" ? "Approaching Readiness" :
                         maturityStage === "late" ? "Ready" : "Not Ready",
        maturity_stage: maturityStage,
        optimal_harvest_days: [
          {
            date: new Date(Date.now() + 2 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
            score: 85,
            is_optimal: true,
            is_acceptable: true,
            is_poor: false,
            weather_summary: "Clear sky",
            precip_chance: 10,
            recommendations: [
              "Excellent harvesting conditions. Prioritize harvesting on this day.",
              "Low humidity increases shattering risk. Consider harvesting in early morning."
            ]
          },
          {
            date: new Date(Date.now() + 3 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
            score: 65,
            is_optimal: false,
            is_acceptable: true,
            is_poor: false,
            weather_summary: "Partly cloudy",
            precip_chance: 20,
            recommendations: [
              "Good harvesting conditions. Suitable for harvest operations."
            ]
          },
          {
            date: new Date(Date.now() + 4 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
            score: 30,
            is_optimal: false,
            is_acceptable: false,
            is_poor: true,
            weather_summary: "Rain",
            precip_chance: 80,
            recommendations: [
              "Poor harvesting conditions. Consider delaying harvest if possible.",
              "High precipitation risk. Not recommended for harvest."
            ]
          }
        ],
        weather_based_recommendations: [
          "Good harvest conditions forecasted in the next few days.",
          "Consider prioritizing harvest operations on favorable days to minimize quality loss."
        ]
      };
      
      setHarvestReadiness(mockData);
      
    } catch (err) {
      console.error('Error evaluating harvest readiness:', err);
      // Don't set error state here to avoid hiding maturity data
    }
  };
  
  // Mock image analysis function
  const handleAnalyzeImage = () => {
    setLoading(true);
    
    // In a real app, this would upload an image and make an API call
    setTimeout(() => {
      const mockAnalysis = {
        crop_type: cropType,
        estimated_maturity_stage: "optimal",
        estimated_moisture_content: 19.5,
        detected_indicators: [
          "Black layer formation detected",
          "Majority of leaves turning yellow to brown",
          "Seeds appear hard and fully developed"
        ],
        confidence_score: 0.85
      };
      
      setMockImageAnalysisData(mockAnalysis);
      setLoading(false);
    }, 1000);
  };
  
  // Format date for display
  const formatDate = (dateString) => {
    const options = { year: 'numeric', month: 'short', day: 'numeric' };
    return new Date(dateString).toLocaleDateString(undefined, options);
  };
  
  // Get color class based on harvest day score
  const getScoreColorClass = (score) => {
    if (score >= 70) return 'score-optimal';
    if (score >= 50) return 'score-acceptable';
    return 'score-poor';
  };
  
  if (loading && !harvestParameters) {
    return <div className="harvest-loading">Loading harvest optimization tools...</div>;
  }
  
  if (error && !harvestParameters) {
    return <div className="harvest-error">{error}</div>;
  }
  
  return (
    <div className="harvest-optimization-container">
      <h2>Harvest Timing Optimization</h2>
      
      {/* Input form section */}
      <div className="harvest-input-section">
        <h3>Analyze Harvest Readiness</h3>
        
        {/* Mock image analysis button */}
        <div className="image-analysis-section">
          <button 
            className="analyze-image-btn"
            onClick={handleAnalyzeImage}
            disabled={loading}
          >
            {loading ? 'Analyzing...' : 'Analyze Crop Image'}
          </button>
          
          {mockImageAnalysisData && (
            <div className="image-analysis-results">
              <h4>Image Analysis Results</h4>
              <div className="analysis-items">
                <div className="analysis-item">
                  <span className="label">Estimated Maturity Stage:</span>
                  <span className="value">{mockImageAnalysisData.estimated_maturity_stage}</span>
                </div>
                <div className="analysis-item">
                  <span className="label">Estimated Moisture Content:</span>
                  <span className="value">{mockImageAnalysisData.estimated_moisture_content}%</span>
                </div>
                <div className="analysis-item">
                  <span className="label">Confidence Score:</span>
                  <span className="value">{(mockImageAnalysisData.confidence_score * 100).toFixed(0)}%</span>
                </div>
              </div>
              <div className="detected-indicators">
                <h5>Detected Indicators:</h5>
                <ul>
                  {mockImageAnalysisData.detected_indicators.map((indicator, index) => (
                    <li key={index}>{indicator}</li>
                  ))}
                </ul>
              </div>
            </div>
          )}
        </div>
        
        <form onSubmit={handleAnalyzeMaturity} className="harvest-form">
          <div className="form-row">
            <div className="form-group">
              <label htmlFor="moisture-content">Moisture Content (%)</label>
              <input
                type="number"
                id="moisture-content"
                value={moistureContent}
                onChange={(e) => setMoistureContent(e.target.value)}
                step="0.1"
                min="0"
                max="50"
                placeholder="Enter moisture %"
              />
            </div>
            
            <div className="form-group">
              <label htmlFor="planting-date">Planting Date</label>
              <input
                type="date"
                id="planting-date"
                value={plantingDate}
                onChange={(e) => setPlantingDate(e.target.value)}
              />
            </div>
            
            <div className="form-group">
              <label htmlFor="flowering-date">Flowering Date</label>
              <input
                type="date"
                id="flowering-date"
                value={floweringDate}
                onChange={(e) => setFloweringDate(e.target.value)}
              />
            </div>
          </div>
          
          <button type="submit" className="analyze-btn" disabled={loading}>
            {loading ? 'Analyzing...' : 'Analyze Harvest Readiness'}
          </button>
        </form>
      </div>
      
      {/* Maturity data results */}
      {maturityData && (
        <div className="maturity-results-section">
          <h3>Maturity Analysis Results</h3>
          
          <div className="maturity-status">
            <div className="maturity-badge">
              {maturityData.maturity_stage} maturity
            </div>
            
            {maturityData.days_to_harvest !== undefined && (
              <div className="days-to-harvest">
                <span className="days-number">{maturityData.days_to_harvest}</span>
                <span className="days-label">days to optimal harvest</span>
              </div>
            )}
          </div>
          
          {maturityData.harvest_window && (
            <div className="harvest-window">
              <h4>Harvest Window</h4>
              <div className="window-dates">
                <div className="window-date">
                  <span className="date-label">Start</span>
                  <span className="date-value">{formatDate(maturityData.harvest_window.start)}</span>
                </div>
                <div className="window-date optimal">
                  <span className="date-label">Optimal</span>
                  <span className="date-value">{formatDate(maturityData.harvest_window.optimal)}</span>
                </div>
                <div className="window-date">
                  <span className="date-label">End</span>
                  <span className="date-value">{formatDate(maturityData.harvest_window.end)}</span>
                </div>
              </div>
            </div>
          )}
          
          <div className="recommendations-box">
            <h4>Recommendations</h4>
            <ul className="recommendations-list">
              {maturityData.recommendations.map((recommendation, index) => (
                <li key={index}>{recommendation}</li>
              ))}
            </ul>
          </div>
        </div>
      )}
      
      {/* Harvest readiness results */}
      {harvestReadiness && (
        <div className="harvest-readiness-section">
          <h3>Harvest Readiness Assessment</h3>
          
          <div className="readiness-score-container">
            <div className="readiness-score">
              <svg viewBox="0 0 36 36" className="circular-chart">
                <path
                  className="circle-bg"
                  d="M18 2.0845
                    a 15.9155 15.9155 0 0 1 0 31.831
                    a 15.9155 15.9155 0 0 1 0 -31.831"
                />
                <path
                  className="circle"
                  strokeDasharray={`${harvestReadiness.readiness_score}, 100`}
                  d="M18 2.0845
                    a 15.9155 15.9155 0 0 1 0 31.831
                    a 15.9155 15.9155 0 0 1 0 -31.831"
                />
                <text x="18" y="20.35" className="score-text">
                  {harvestReadiness.readiness_score}%
                </text>
              </svg>
              <div className="readiness-level">{harvestReadiness.readiness_level}</div>
            </div>
          </div>
          
          {harvestReadiness.optimal_harvest_days && harvestReadiness.optimal_harvest_days.length > 0 && (
            <div className="optimal-days-section">
              <h4>Optimal Harvest Days</h4>
              <div className="optimal-days-list">
                {harvestReadiness.optimal_harvest_days.map((day, index) => (
                  <div 
                    key={index} 
                    className={`harvest-day-card ${
                      day.is_optimal ? 'optimal-day' : 
                      day.is_acceptable ? 'acceptable-day' : 'poor-day'
                    }`}
                  >
                    <div className="day-date">{formatDate(day.date)}</div>
                    <div className="day-weather">
                      <span className="weather-description">{day.weather_summary}</span>
                      <span className="precipitation">
                        <span className="precip-icon">💧</span>
                        <span className="precip-value">{day.precip_chance}%</span>
                      </span>
                    </div>
                    <div className={`day-score ${getScoreColorClass(day.score)}`}>
                      Score: {day.score}/100
                    </div>
                    <ul className="day-recommendations">
                      {day.recommendations.map((rec, recIndex) => (
                        <li key={recIndex}>{rec}</li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </div>
          )}
          
          {harvestReadiness.weather_based_recommendations && (
            <div className="weather-recommendations">
              <h4>Weather-Based Recommendations</h4>
              <ul>
                {harvestReadiness.weather_based_recommendations.map((rec, index) => (
                  <li key={index}>{rec}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
      
      {/* Harvest parameters reference */}
      {harvestParameters && (
        <div className="harvest-parameters-section">
          <h3>Harvest Parameters for {cropType}</h3>
          
          <div className="parameter-card">
            <h4>Optimal Moisture Content</h4>
            <p>
              <strong>{harvestParameters.optimal_moisture.min}% - {harvestParameters.optimal_moisture.max}%</strong>
            </p>
          </div>
          
          <div className="parameters-expandable">
            <details>
              <summary>Visual Indicators</summary>
              <ul>
                {harvestParameters.visual_indicators.map((indicator, index) => (
                  <li key={index}>{indicator}</li>
                ))}
              </ul>
            </details>
            
            <details>
              <summary>Harvesting Notes</summary>
              <ul>
                {harvestParameters.harvesting_notes.map((note, index) => (
                  <li key={index}>{note}</li>
                ))}
              </ul>
            </details>
            
            <details>
              <summary>Weather Considerations</summary>
              <ul>
                {harvestParameters.weather_considerations.map((consideration, index) => (
                  <li key={index}>{consideration}</li>
                ))}
              </ul>
            </details>
          </div>
        </div>
      )}
    </div>
  );
};

export default HarvestOptimization;