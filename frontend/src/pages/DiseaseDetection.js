import React, { useState } from "react";
import UploadForm from "../components/UploadForm";
import PredictionResult from "../components/PredictionResult";
import AnalyticsDashboard from "../components/AnalyticsDashboard";
import HistoryView from "../components/HistoryView";
import "../styles/DiseaseDetection.css";
import AnalysisResults from "../components/AnalysisResultsUI";
import TreatmentTimeline from "../components/TreatmentTimeline";
import SustainablePractices from "../components/SustainablePractices";

const DiseaseDetection = () => {
  const [predictionResult, setPredictionResult] = useState(null);
  const [showTips, setShowTips] = useState(true);
  const [activeTab, setActiveTab] = useState("upload");

  const handlePrediction = (result) => {
    setPredictionResult(result);
    setShowTips(false);
    // If we get a prediction, switch to the results tab
    if (result) {
      setActiveTab("results");
    }
  };

  const handleHistorySelect = (result) => {
    setPredictionResult(result);
    setShowTips(false);
    setActiveTab("results");
  };

  return (
    <div className="disease-detection-container">
      <div className="page-header">
        <h1>Crop Health Monitoring</h1>
        <p>
          Analyze crop health, detect diseases, and get treatment
          recommendations
        </p>
      </div>

      <div className="tabs">
        <button
          className={`tab-btn ${activeTab === "upload" ? "active" : ""}`}
          onClick={() => setActiveTab("upload")}
        >
          Upload
        </button>
        <button
          className={`tab-btn ${activeTab === "results" ? "active" : ""}`}
          onClick={() => setActiveTab("results")}
          disabled={!predictionResult}
        >
          Results
        </button>
        <button
          className={`tab-btn ${activeTab === "treatment" ? "active" : ""}`}
          onClick={() => setActiveTab("treatment")}
          disabled={!predictionResult}
        >
          Treatment Analysis
        </button>
        <button
          className={`tab-btn ${activeTab === "history" ? "active" : ""}`}
          onClick={() => setActiveTab("history")}
        >
          History
        </button>
        <button
          className={`tab-btn ${activeTab === "analytics" ? "active" : ""}`}
          onClick={() => setActiveTab("analytics")}
        >
          Analytics
        </button>
      </div>

      <div className="tab-content">
        {activeTab === "upload" && (
          <div className="detection-content">
            <div className="upload-section">
              <div className="panel">
                <h2>Upload Image</h2>
                <UploadForm onPrediction={handlePrediction} />
              </div>

              {showTips && !predictionResult && (
                <div className="tips-panel">
                  <h3>Tips for best results:</h3>
                  <ul>
                    <li>Take clear, well-lit photos</li>
                    <li>Focus on affected plant parts</li>
                    <li>Include multiple angles if possible</li>
                    <li>Avoid shadows or glare</li>
                  </ul>
                  <div className="disclaimer">
                    <p>
                      ⚠️ Our AI provides guidance, but consult with agricultural
                      experts for verification and treatment.
                    </p>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {activeTab === "results" && predictionResult && (
          <div className="results-content">
            <div className="results-wrapper">
              <AnalysisResults result={predictionResult} />
              <div className="action-buttons">
                <button
                  className="secondary-btn"
                  onClick={() => setActiveTab("upload")}
                >
                  New Analysis
                </button>
                <button
                  className="secondary-btn"
                  onClick={() => setActiveTab("treatment")}
                >
                  View Treatment Analysis
                </button>
                <button
                  className="secondary-btn"
                  onClick={() => setActiveTab("history")}
                >
                  View History
                </button>
              </div>
            </div>
          </div>
        )}

        {activeTab === "treatment" && predictionResult && (
          <div className="treatment-content">
            <TreatmentTimeline 
              predictionId={predictionResult.id || "temp-id"} 
              predictionResult={predictionResult} 
            />
            
            <div className="action-buttons">
              <button
                className="secondary-btn"
                onClick={() => setActiveTab("results")}
              >
                Back to Results
              </button>
              <button
                className="secondary-btn"
                onClick={() => setActiveTab("upload")}
              >
                New Analysis
              </button>
            </div>
          </div>
        )}

        {activeTab === "history" && (
          <div className="history-content">
            <HistoryView onSelectResult={handleHistorySelect} />
          </div>
        )}

        {activeTab === "analytics" && (
          <div className="analytics-content">
            <AnalyticsDashboard />
          </div>
        )}
      </div>

      <div className="info-section">
        <h2>About Our Crop Health Monitoring</h2>
        <div className="info-cards">
          <div className="info-card">
            <h3>How It Works</h3>
            <p>
              Our AI model has been trained on over 100,000 images of plant
              diseases to accurately identify common crop ailments affecting
              Iowa's major crops.
            </p>
          </div>
          <div className="info-card">
            <h3>Supported Crops</h3>
            <p>
              Currently supports disease detection for corn, soybeans, wheat,
              and sorghum - Iowa's major crop plants.
            </p>
          </div>
          <div className="info-card">
            <h3>Treatment Advice</h3>
            <p>
              Receive customized treatment recommendations based on identified
              diseases and best agricultural practices.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DiseaseDetection;