import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import ReportExport from '../components/ReportExport';
import TreatmentTimeline from '../components/TreatmentTimeline';
import SustainablePractices from '../components/SustainablePractices';
import HarvestOptimization from '../components/HarvestOptimization';
import '../components/ReportExport.css';
import './ResultPage.css';
import { API_BASE_URL } from '../config';

const ResultPage = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [predictionResult, setPredictionResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    // In a real app, fetch the prediction result from the API
    // For this example, we'll use mock data
    const fetchPredictionResult = async () => {
      try {
        // Simulating API fetch with timeout
        setTimeout(() => {
          const mockResult = {
            id: id,
            disease_name: "Leaf Rust",
            confidence: 95.7,
            crop_type: "Sorghum",
            timestamp: new Date().toISOString(),
            image_url: "https://example.com/sample-leaf.jpg",
            treatments: [
              {
                name: "Fungicide Application",
                application: "Foliar spray",
                timing: "Within 7 days",
                notes: "Apply in early morning or late evening"
              },
              {
                name: "Field Monitoring",
                application: "Visual inspection",
                timing: "Weekly for next 30 days",
                notes: "Check for disease spread"
              }
            ]
          };
          
          setPredictionResult(mockResult);
          setLoading(false);
        }, 1000);
        
        // In a real app, fetch from API:
        // const response = await fetch(`${API_BASE_URL}/predictions/${id}`);
        // if (!response.ok) throw new Error('Failed to fetch prediction');
        // const data = await response.json();
        // setPredictionResult(data);
        // setLoading(false);
      } catch (err) {
        setError(err.message);
        setLoading(false);
      }
    };

    fetchPredictionResult();
  }, [id]);

  if (loading) {
    return <div className="loading">Loading results...</div>;
  }

  if (error) {
    return <div className="error">Error: {error}</div>;
  }

  if (!predictionResult) {
    return <div className="not-found">Prediction not found</div>;
  }

  return (
    <div className="result-page">
      <div className="result-header">
        <h1>Disease Detection Result</h1>
        <button className="back-button" onClick={() => navigate('/')}>
          Back to Home
        </button>
      </div>
      
      <div className="result-container">
        <div className="result-image">
          <img src={predictionResult.image_url} alt="Analyzed crop" />
        </div>
        
        <div className="result-details">
          <div className="result-card">
            <h2>Detection Results</h2>
            <div className="result-item">
              <span className="label">Disease:</span>
              <span className="value">{predictionResult.disease_name}</span>
            </div>
            <div className="result-item">
              <span className="label">Confidence:</span>
              <span className="value">{predictionResult.confidence}%</span>
            </div>
            <div className="result-item">
              <span className="label">Crop Type:</span>
              <span className="value">{predictionResult.crop_type}</span>
            </div>
            <div className="result-item">
              <span className="label">Analysis Date:</span>
              <span className="value">
                {new Date(predictionResult.timestamp).toLocaleString()}
              </span>
            </div>
          </div>
          
          <div className="treatment-card">
            <h2>Recommended Treatments</h2>
            {predictionResult.treatments.map((treatment, index) => (
              <div key={index} className="treatment-item">
                <h3>{treatment.name}</h3>
                <div className="treatment-details">
                  <p><strong>Application:</strong> {treatment.application}</p>
                  <p><strong>Timing:</strong> {treatment.timing}</p>
                  {treatment.notes && (
                    <p><strong>Notes:</strong> {treatment.notes}</p>
                  )}
                </div>
              </div>
            ))}
          </div>
          
          {/* Export Component */}
          <ReportExport 
            predictionId={predictionResult.id} 
            predictionData={predictionResult} 
          />
          
          {/* Treatment Timeline Component */}
          <TreatmentTimeline
            predictionId={predictionResult.id}
            predictionResult={predictionResult}
          />
          
          {/* Sustainable Practices Component */}
          <SustainablePractices
            predictionResult={predictionResult}
          />
          
          {/* Harvest Optimization Component */}
          <HarvestOptimization
            predictionResult={predictionResult}
          />
        </div>
      </div>
    </div>
  );
};

export default ResultPage;