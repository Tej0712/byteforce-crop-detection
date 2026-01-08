import React, { useState } from "react";
import axios from "axios";
import "../styles/CornDiseaseDetection.css";

const CornDiseaseDetection = () => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState("upload");
  const [geminiAnalysis, setGeminiAnalysis] = useState(null);
  const [geminiLoading, setGeminiLoading] = useState(false);
  const [geminiError, setGeminiError] = useState(null);

  // Handle file selection
  const handleFileChange = (event) => {
    const file = event.target.files[0];
    setSelectedFile(file);
    
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setPreview(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  // Handle form submission
  const handleSubmit = async () => {
    if (!selectedFile) {
      setError("Please upload an image of a corn leaf.");
      return;
    }

    setLoading(true);
    setError(null);
    
    try {
      // Create form data
      const formData = new FormData();
      formData.append("file", selectedFile);
      
      // Send to Corn disease detection API
      const response = await axios.post("http://localhost:8000/api/corn/predict", formData, {
        headers: {
          "Content-Type": "multipart/form-data"
        }
      });
      
      if (response && response.data) {
        setResults(response.data);
        setActiveTab("results");
      }
    } catch (err) {
      console.error("Error detecting corn disease:", err);
      setError("Failed to analyze. Please try again with a clearer image of a corn leaf.");
    } finally {
      setLoading(false);
    }
  };

  // Request Gemini analysis
  const requestGeminiAnalysis = async () => {
    if (!results || !results.predictions || results.predictions.length === 0) {
      setGeminiError("No disease prediction available for analysis.");
      return;
    }

    setGeminiLoading(true);
    setGeminiError(null);

    try {
      // Get the top prediction
      const topPrediction = results.predictions[0];
      
      // Create prompt for Gemini
      const prompt = `
        You are an agricultural expert specializing in corn diseases in Iowa.
        
        Disease Detected: ${topPrediction.class_name.replace('_', ' ')}
        Confidence: ${topPrediction.confidence}
        
        Please provide:
        1. A comprehensive analysis of this disease specific to Iowa's climate and growing conditions
        2. Detailed treatment options with organic and conventional approaches
        3. Prevention strategies specifically for Iowa corn growers
        4. Expected impact on yield if untreated
        5. Timing considerations for treatment in Iowa's growing season
        6. Economic threshold considerations for treatment decisions
        7. Local resources where Iowa farmers can get assistance
        
        Format your response in well-structured sections with clear headings.
      `;
      
      // Call Gemini API via our backend
      const response = await axios.post("http://localhost:8000/api/gemini/analyze", {
        prompt: prompt,
        model: "gemini-1.5-pro",
        maxTokens: 2048
      });
      
      if (response && response.data) {
        setGeminiAnalysis(response.data);
        setActiveTab("treatment");
      }
    } catch (err) {
      console.error("Error getting Gemini analysis:", err);
      setGeminiError("Failed to get AI-powered treatment analysis. Please try again later.");
    } finally {
      setGeminiLoading(false);
    }
  };

  // Reset form
  const handleReset = () => {
    setSelectedFile(null);
    setPreview(null);
    setResults(null);
    setError(null);
    setGeminiAnalysis(null);
    setGeminiError(null);
    setActiveTab("upload");
  };

  // Format Gemini response - converts markdown-like text to HTML
  const formatGeminiResponse = (text) => {
    if (!text) return "";
    
    // Convert markdown headings to HTML
    let formattedText = text.replace(/## (.*?)$/gm, '<h3>$1</h3>');
    formattedText = formattedText.replace(/### (.*?)$/gm, '<h4>$1</h4>');
    
    // Convert markdown lists to HTML
    formattedText = formattedText.replace(/^\s*- (.*?)$/gm, '<li>$1</li>');
    formattedText = formattedText.split(/(?=<li>)/).map(item => {
      if (item.startsWith("<li>")) {
        return `<ul>${item}</ul>`;
      }
      return item;
    }).join("");
    
    // Convert double newlines to paragraphs
    formattedText = formattedText.replace(/\n\n+/g, '</p><p>');
    
    // Wrap in paragraph tags
    formattedText = `<p>${formattedText}</p>`;
    
    // Clean up any duplicate tags
    formattedText = formattedText.replace(/<\/p><p><\/ul>/g, '</ul>');
    formattedText = formattedText.replace(/<p><ul>/g, '<ul>');
    
    return formattedText;
  };

  return (
    <div className="corn-disease-container">
      <div className="page-header">
        <h1>🌽 Corn Leaf Disease Detection</h1>
        <p>
          Identify diseases in corn crops and get treatment recommendations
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
          disabled={!results}
        >
          Results
        </button>
        <button
          className={`tab-btn ${activeTab === "treatment" ? "active" : ""}`}
          onClick={() => activeTab === "treatment" ? null : requestGeminiAnalysis()}
          disabled={!results || geminiLoading}
        >
          {geminiLoading ? "Analyzing..." : "Iowa Treatment Analysis"}
        </button>
        <button
          className={`tab-btn ${activeTab === "diseases" ? "active" : ""}`}
          onClick={() => setActiveTab("diseases")}
        >
          Diseases Info
        </button>
      </div>

      <div className="tab-content">
        {activeTab === "upload" && (
          <div className="upload-container">
            <div className="upload-panel">
              <h3>Upload Corn Leaf Image</h3>
              <div className="upload-area">
                {preview ? (
                  <div className="preview-container">
                    <img src={preview} alt="Preview" className="preview-image" />
                    <div className="preview-buttons">
                      <button className="reset-btn" onClick={() => { setSelectedFile(null); setPreview(null); }}>
                        Change Image
                      </button>
                      <button 
                        className="analyze-btn"
                        onClick={handleSubmit}
                        disabled={loading}
                      >
                        {loading ? "Analyzing..." : "Analyze Image"}
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="dropzone">
                    <input
                      type="file"
                      accept="image/*"
                      onChange={handleFileChange}
                      id="file-input"
                      className="file-input"
                    />
                    <label htmlFor="file-input" className="file-label">
                      <div className="upload-icon">📁</div>
                      <div className="upload-text">Drag and drop or click to select a corn leaf image</div>
                    </label>
                  </div>
                )}
              </div>
              {error && <div className="error-message">{error}</div>}
              
              <div className="upload-tips">
                <h4>For best results:</h4>
                <ul>
                  <li>Use clear, well-lit photos of corn leaves</li>
                  <li>Focus on leaves showing symptoms</li>
                  <li>Include multiple affected leaves if possible</li>
                  <li>Avoid shadows or glare on the leaf surface</li>
                </ul>
              </div>
            </div>
          </div>
        )}

        {activeTab === "results" && results && (
          <div className="results-container">
            <div className="results-panel">
              <div className="result-header">
                <h3>Disease Detection Results</h3>
                <div className="header-buttons">
                  <button 
                    className="gemini-btn"
                    onClick={requestGeminiAnalysis}
                    disabled={geminiLoading}
                  >
                    {geminiLoading ? "Analyzing..." : "Get Iowa Analysis"}
                  </button>
                  <button className="new-analysis-btn" onClick={handleReset}>
                    New Analysis
                  </button>
                </div>
              </div>
              
              <div className="results-content">
                <div className="result-image-container">
                  <img src={preview} alt="Analyzed Leaf" className="result-image" />
                  <div className="image-overlay">
                    <span className="image-label">Analyzed Image</span>
                  </div>
                </div>
                
                <div className="analysis-details">
                  {results.predictions && results.predictions.length > 0 && (
                    <div className="prediction-results">
                      <h4>Detected Diseases:</h4>
                      <div className="predictions-list">
                        {results.predictions.map((prediction, index) => (
                          <div 
                            key={index} 
                            className={`prediction-item ${index === 0 ? 'top-prediction' : ''}`}
                          >
                            <div className="prediction-rank">#{prediction.rank}</div>
                            <div className="prediction-details">
                              <div className="prediction-name">{prediction.class_name.replace('_', ' ')}</div>
                              <div className="prediction-confidence">
                                Confidence: {prediction.confidence}
                                <div className="confidence-bar">
                                  <div 
                                    className="confidence-fill" 
                                    style={{ width: `${parseFloat(prediction.confidence)}` }}
                                  ></div>
                                </div>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                  
                  {results.treatment && (
                    <div className="treatment-recommendations">
                      <h4>Basic Treatment Recommendations</h4>
                      <div className="treatment-details">
                        <p className="treatment-method">
                          <strong>Treatment:</strong> {results.treatment.treatment}
                        </p>
                        {results.treatment.prevention && results.treatment.prevention.length > 0 && (
                          <div className="prevention-methods">
                            <p><strong>Prevention:</strong></p>
                            <ul className="prevention-list">
                              {results.treatment.prevention.map((method, index) => (
                                <li key={index}>{method}</li>
                              ))}
                            </ul>
                          </div>
                        )}
                      </div>
                      <div className="treatment-upgrade-prompt">
                        <p>Want Iowa-specific treatment options and in-depth analysis? Click "Get Iowa Analysis" above.</p>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "treatment" && (
          <div className="treatment-analysis-container">
            <div className="treatment-panel">
              <div className="treatment-header">
                <h3>Iowa-Specific Corn Disease Treatment Analysis</h3>
                <button className="back-btn" onClick={() => setActiveTab("results")}>
                  Back to Results
                </button>
              </div>
              
              {geminiLoading ? (
                <div className="gemini-loading">
                  <div className="loading-spinner"></div>
                  <p>Analyzing with Gemini AI, creating Iowa-specific treatment plan...</p>
                </div>
              ) : geminiError ? (
                <div className="gemini-error">
                  <h4>Error</h4>
                  <p>{geminiError}</p>
                  <button 
                    className="retry-btn"
                    onClick={requestGeminiAnalysis}
                  >
                    Try Again
                  </button>
                </div>
              ) : geminiAnalysis ? (
                <div className="gemini-results">
                  <div className="gemini-badge">
                    <img src="/images/gemini-logo.png" alt="Gemini AI" className="gemini-logo" />
                    <span>Powered by Gemini AI</span>
                  </div>
                  
                  <div 
                    className="gemini-content"
                    dangerouslySetInnerHTML={{ __html: formatGeminiResponse(geminiAnalysis.text) }}
                  />
                  
                  <div className="iowa-resources">
                    <h4>Additional Iowa Corn Resources</h4>
                    <div className="resource-links">
                      <a href="https://crops.extension.iastate.edu/corn" target="_blank" rel="noopener noreferrer">
                        Iowa State University Extension - Corn Production
                      </a>
                      <a href="https://www.iowacorn.org/" target="_blank" rel="noopener noreferrer">
                        Iowa Corn Growers Association
                      </a>
                      <a href="https://agriculture.uiowa.edu/" target="_blank" rel="noopener noreferrer">
                        University of Iowa Agricultural Sciences
                      </a>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="gemini-prompt">
                  <p>Click "Get Iowa Analysis" on the results page to generate Iowa-specific treatment recommendations.</p>
                </div>
              )}
            </div>
          </div>
        )}

        {activeTab === "diseases" && (
          <div className="diseases-container">
            <div className="diseases-panel">
              <h3>Common Corn Leaf Diseases</h3>
              <div className="diseases-grid">
                <div className="disease-card">
                  <div className="disease-header">
                    <h4>Northern Corn Leaf Blight</h4>
                  </div>
                  <div className="disease-content">
                    <p className="disease-description">
                      Northern Corn Leaf Blight (NCLB) is a fungal disease caused by Exserohilum turcicum. It's one of the most significant foliar diseases of corn.
                    </p>
                    <h5>Symptoms:</h5>
                    <ul>
                      <li>Long, elliptical gray-green to tan lesions (1-6 inches)</li>
                      <li>Lesions appear first on lower leaves and move upward</li>
                      <li>Lesions may coalesce, blighting entire leaves</li>
                      <li>Spores appear as dark areas within lesions</li>
                    </ul>
                    <h5>Treatment:</h5>
                    <p>Apply appropriate fungicides early when symptoms first appear. Use strobilurin or triazole fungicides, especially during wet, humid conditions.</p>
                  </div>
                </div>
                
                <div className="disease-card">
                  <div className="disease-header">
                    <h4>Gray Leaf Spot</h4>
                  </div>
                  <div className="disease-content">
                    <p className="disease-description">
                      Gray Leaf Spot is caused by the fungus Cercospora zeae-maydis. This disease thrives in warm, humid conditions and no-till systems.
                    </p>
                    <h5>Symptoms:</h5>
                    <ul>
                      <li>Small, rectangular lesions that are tan to gray</li>
                      <li>Lesions follow leaf veins and have distinct straight edges</li>
                      <li>Lesions expand and may coalesce, killing entire leaves</li>
                      <li>Lower leaves are affected first</li>
                    </ul>
                    <h5>Treatment:</h5>
                    <p>Fungicide applications containing strobilurins or triazoles are most effective when applied early. Rotate crops and till residue to reduce disease pressure.</p>
                  </div>
                </div>
                
                <div className="disease-card">
                  <div className="disease-header">
                    <h4>Common Rust</h4>
                  </div>
                  <div className="disease-content">
                    <p className="disease-description">
                      Common Rust is caused by the fungus Puccinia sorghi and appears as small, circular to elongated pustules on leaf surfaces.
                    </p>
                    <h5>Symptoms:</h5>
                    <ul>
                      <li>Small, circular to elongated cinnamon-brown pustules</li>
                      <li>Pustules occur on both upper and lower leaf surfaces</li>
                      <li>Pustules rupture leaves, releasing reddish-brown spores</li>
                      <li>Severe infections can cause leaf yellowing and death</li>
                    </ul>
                    <h5>Treatment:</h5>
                    <p>Apply fungicides when rust is first observed and environmental conditions favor disease development. Plant resistant hybrids when available.</p>
                  </div>
                </div>
                
                <div className="disease-card">
                  <div className="disease-header">
                    <h4>Southern Corn Leaf Blight</h4>
                  </div>
                  <div className="disease-content">
                    <p className="disease-description">
                      Southern Corn Leaf Blight is caused by Bipolaris maydis (Cochliobolus heterostrophus) and can cause significant yield losses under favorable conditions.
                    </p>
                    <h5>Symptoms:</h5>
                    <ul>
                      <li>Tan lesions with brownish borders, parallel to leaf veins</li>
                      <li>Lesions are smaller and more numerous than NCLB</li>
                      <li>Lesions may have concentric zones within them</li>
                      <li>Can affect husks and kernels in severe cases</li>
                    </ul>
                    <h5>Treatment:</h5>
                    <p>Apply appropriate fungicides if disease appears before tasseling. Crop rotation and residue management are important preventive measures.</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      <div className="info-section">
        <h2>About Corn Leaf Disease Detection</h2>
        <div className="info-cards">
          <div className="info-card">
            <h3>How It Works</h3>
            <p>
              Our AI model has been trained on thousands of images of corn leaf diseases to accurately identify common issues affecting corn crops.
            </p>
          </div>
          <div className="info-card">
            <h3>Supported Diseases</h3>
            <p>
              Currently detects Northern Corn Leaf Blight, Gray Leaf Spot, Common Rust, and Southern Corn Leaf Blight - the most prevalent diseases affecting corn in Iowa.
            </p>
          </div>
          <div className="info-card">
            <h3>Treatment Advice</h3>
            <p>
              Receive customized treatment recommendations based on identified diseases and best agricultural practices, with Iowa-specific guidance powered by Google's Gemini AI.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CornDiseaseDetection;