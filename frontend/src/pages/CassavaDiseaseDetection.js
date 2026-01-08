import React, { useState } from "react";
import axios from "axios";
import "../styles/CassavaDiseaseDetection.css";

const CassavaDiseaseDetection = () => {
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
      reader.onloadend = () => setPreview(reader.result);
      reader.readAsDataURL(file);
    }
  };

  // Submit to cassava model
  const handleSubmit = async () => {
    if (!selectedFile) {
      setError("Please upload an image of a cassava leaf.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append("file", selectedFile);
      const response = await axios.post("http://localhost:8000/api/cassava/predict", formData, {
        headers: { "Content-Type": "multipart/form-data" }
      });
      setResults(response.data);
      setActiveTab("results");
    } catch (err) {
      console.error(err);
      setError("Failed to analyze. Please try again with a clearer image of a cassava leaf.");
    } finally {
      setLoading(false);
    }
  };

  // Request Gemini analysis
  const requestGeminiAnalysis = async () => {
    if (!results?.predictions?.length) {
      setGeminiError("No disease prediction available for analysis.");
      return;
    }
    setGeminiLoading(true);
    setGeminiError(null);
    try {
      const top = results.predictions[0];
      const prompt = `
You are an agricultural expert specializing in cassava diseases in Iowa.

Disease Detected: ${top.class_name.replace(/_/g, " ")}
Confidence: ${top.confidence}

Please provide:
1. A comprehensive analysis of this disease specific to Iowa’s climate and growing conditions
2. Detailed treatment options (organic and conventional)
3. Prevention strategies for Iowa cassava growers
4. Expected impact on yield and tuber quality
5. Timing considerations within Iowa’s growing season
6. Local Iowa resources for cassava growers seeking assistance
Format your response with clear section headings.
      `;
      const resp = await axios.post("http://localhost:8000/api/gemini/analyze", {
        prompt,
        model: "gemini-1.5-pro",
        maxTokens: 2048
      });
      setGeminiAnalysis(resp.data);
      setActiveTab("treatment");
    } catch (err) {
      console.error(err);
      setGeminiError("Failed to get AI-powered treatment analysis. Please try again later.");
    } finally {
      setGeminiLoading(false);
    }
  };

  // Reset everything
  const handleReset = () => {
    setSelectedFile(null);
    setPreview(null);
    setResults(null);
    setError(null);
    setGeminiAnalysis(null);
    setGeminiError(null);
    setActiveTab("upload");
  };

  // Convert markdown-like text to HTML
  const formatGeminiResponse = (text) => {
    if (!text) return "";
    let html = text
      .replace(/## (.*?$)/gm, "<h3>$1</h3>")
      .replace(/### (.*?$)/gm, "<h4>$1</h4>")
      .replace(/^\s*-\s+(.*?$)/gm, "<li>$1</li>");
    html = html
      .split(/(?=<li>)/)
      .map((part) => (part.startsWith("<li>") ? `<ul>${part}</ul>` : part))
      .join("")
      .replace(/\n\n+/g, "</p><p>");
    html = `<p>${html}</p>`;
    html = html.replace(/<\/p><p><\/ul>/g, "</ul>").replace(/<p><ul>/g, "<ul>");
    return html;
  };

  return (
    <div className="cassava-disease-container">
      <div className="page-header">
        <h1>🥔 Cassava Leaf Disease Detection</h1>
        <p>Identify diseases in cassava crops and get treatment recommendations</p>
      </div>

      <div className="tabs">
        <button className={`tab-btn ${activeTab==="upload"?"active":""}`} onClick={()=>setActiveTab("upload")}>Upload</button>
        <button className={`tab-btn ${activeTab==="results"?"active":""}`} onClick={()=>setActiveTab("results")} disabled={!results}>Results</button>
        <button className={`tab-btn ${activeTab==="treatment"?"active":""}`} onClick={requestGeminiAnalysis} disabled={!results || geminiLoading}>
          {geminiLoading ? "Analyzing..." : "Iowa Treatment Analysis"}
        </button>
        <button className={`tab-btn ${activeTab==="diseases"?"active":""}`} onClick={()=>setActiveTab("diseases")}>Diseases Info</button>
      </div>

      <div className="tab-content">
        {activeTab==="upload" && (
          <div className="upload-container">
            <div className="upload-panel">
              <h3>Upload Cassava Leaf Image</h3>
              <div className="upload-area">
                {preview ? (
                  <div className="preview-container">
                    <img src={preview} alt="Preview" className="preview-image"/>
                    <div className="preview-buttons">
                      <button className="reset-btn" onClick={()=>{setSelectedFile(null);setPreview(null);}}>Change Image</button>
                      <button className="analyze-btn" onClick={handleSubmit} disabled={loading}>
                        {loading ? "Analyzing..." : "Analyze Image"}
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="dropzone">
                    <input type="file" accept="image/*" onChange={handleFileChange} id="file-input" className="file-input"/>
                    <label htmlFor="file-input" className="file-label">
                      <div className="upload-icon">📁</div>
                      <div className="upload-text">Drag and drop or click to select a cassava leaf image</div>
                    </label>
                  </div>
                )}
              </div>
              {error && <div className="error-message">{error}</div>}
              <div className="upload-tips">
                <h4>For best results:</h4>
                <ul>
                  <li>Use clear, well-lit photos of cassava leaves</li>
                  <li>Focus on leaves showing symptoms</li>
                  <li>Include multiple affected leaves if possible</li>
                  <li>Avoid shadows or glare on the leaf surface</li>
                </ul>
              </div>
            </div>
          </div>
        )}

        {activeTab==="results" && results && (
          <div className="results-container">
            <div className="results-panel">
              <div className="result-header">
                <h3>Disease Detection Results</h3>
                <div>
                  <button className="new-analysis-btn" onClick={handleReset}>New Analysis</button>
                </div>
              </div>
              <div className="results-content">
                <div className="result-image-container">
                  <img src={preview} alt="Analyzed Leaf" className="result-image"/>
                  <div className="image-overlay"><span className="image-label">Analyzed Image</span></div>
                </div>
                <div className="analysis-details">
                  {results.predictions?.length > 0 && (
                    <div className="prediction-results">
                      <h4>Detected Diseases:</h4>
                      <div className="predictions-list">
                        {results.predictions.map((p,i)=>(
                          <div key={i} className={`prediction-item ${i===0?"top-prediction":""}`}>
                            <div className="prediction-rank">#{p.rank}</div>
                            <div className="prediction-details">
                              <div className="prediction-name">{p.class_name.replace(/_/g," ")}</div>
                              <div className="prediction-confidence">
                                Confidence: {p.confidence}
                                <div className="confidence-bar">
                                  <div className="confidence-fill" style={{width: `${parseFloat(p.confidence)}`}}/>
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
                      <h4>Treatment Recommendations</h4>
                      <p className="treatment-method"><strong>Treatment:</strong> {results.treatment.treatment}</p>
                      {results.treatment.prevention?.length>0 && (
                        <div className="prevention-methods">
                          <p><strong>Prevention:</strong></p>
                          <ul className="prevention-list">
                            {results.treatment.prevention.map((m,i)=><li key={i}>{m}</li>)}
                          </ul>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab==="treatment" && (
          <div className="treatment-analysis-container">
            <div className="treatment-panel">
              <div className="treatment-header">
                <h3>Iowa-Focused Cassava Treatment Analysis</h3>
                <button className="back-btn" onClick={()=>setActiveTab("results")}>Back to Results</button>
              </div>
              {geminiLoading ? (
                <div className="gemini-loading"><p>Analyzing with Gemini AI...</p></div>
              ) : geminiError ? (
                <div className="gemini-error"><p>{geminiError}</p><button className="retry-btn" onClick={requestGeminiAnalysis}>Try Again</button></div>
              ) : geminiAnalysis ? (
                <div className="gemini-results">
                  <div className="gemini-badge"><span>Powered by Gemini AI</span></div>
                  <div className="gemini-content" dangerouslySetInnerHTML={{__html: formatGeminiResponse(geminiAnalysis.text)}}/>
                </div>
              ) : null}
            </div>
          </div>
        )}

        {activeTab==="diseases" && (
          <div className="diseases-container">
            <div className="diseases-panel">
              <h3>Common Cassava Leaf Diseases</h3>
              <div className="diseases-grid">
                {/* ... (disease cards as before) ... */}
              </div>
            </div>
          </div>
        )}
      </div>

      <div className="info-section">
        <h2>About Cassava Leaf Disease Detection</h2>
        <div className="info-cards">
          <div className="info-card">
            <h3>How It Works</h3>
            <p>Our AI model was trained on thousands of cassava leaf images to accurately identify common issues.</p>
          </div>
          <div className="info-card">
            <h3>Supported Diseases</h3>
            <p>Detects Cassava Mosaic, Brown Streak, Bacterial Blight, Green Mite Damage.</p>
          </div>
          <div className="info-card">
            <h3>Treatment Advice</h3>
            <p>Get both basic and Iowa‑focused recommendations powered by Gemini AI.</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CassavaDiseaseDetection;