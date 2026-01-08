import React, { useState, useRef, useEffect } from "react";
import axios from "axios";
import "../styles/CropDetection.css"; // Make sure to create this CSS file

const CropDetection = () => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [plantName, setPlantName] = useState("");
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);
  const [plantsList, setPlantsList] = useState([]);
  const [searchQuery, setSearchQuery] = useState("");
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const [isCameraOn, setIsCameraOn] = useState(false);

  // Load plant list on component mount
  useEffect(() => {
    if (searchQuery) {
      searchPlants(searchQuery);
    }
  }, [searchQuery]);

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

  // Camera functions
  const startCamera = () => {
    navigator.mediaDevices.getUserMedia({ video: true }).then((stream) => {
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        setIsCameraOn(true);
      }
    });
  };

  const capturePhoto = () => {
    if (videoRef.current && canvasRef.current) {
      const video = videoRef.current;
      const canvas = canvasRef.current;
      
      // Set canvas dimensions to match video
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      
      // Draw the video frame to the canvas
      const context = canvas.getContext("2d");
      context.drawImage(video, 0, 0, canvas.width, canvas.height);
      
      // Convert to blob and create a file
      canvas.toBlob((blob) => {
        const file = new File([blob], "camera-capture.jpg", { type: "image/jpeg" });
        setSelectedFile(file);
        
        // Create preview
        const reader = new FileReader();
        reader.onloadend = () => {
          setPreview(reader.result);
        };
        reader.readAsDataURL(file);
      }, "image/jpeg");
      
      // Turn off camera
      stopCamera();
    }
  };

  const stopCamera = () => {
    if (videoRef.current && videoRef.current.srcObject) {
      const tracks = videoRef.current.srcObject.getTracks();
      tracks.forEach(track => track.stop());
      videoRef.current.srcObject = null;
      setIsCameraOn(false);
    }
  };

  // Search for plants using Google Knowledge Graph API
  const searchPlants = async (query) => {
    if (!query) return;
    
    try {
      setLoading(true);
      // Use Google Knowledge Graph API instead of previous plant API
      const response = await axios.post(`http://localhost:8000/api/google-search`, {
        query: query
      });
      
      if (response.data && response.data.results) {
        // Transform Google API results to match the format expected by the UI
        const transformedResults = response.data.results.map((plant, index) => ({
          id: index,
          common_name: plant.name,
          scientific_name: plant.scientificName ? [plant.scientificName] : [],
          default_image: plant.image ? {
            thumbnail: plant.image,
            medium_url: plant.image
          } : null
        }));
        
        setPlantsList(transformedResults);
      }
    } catch (err) {
      console.error("Error searching plants:", err);
      setError("Failed to search for plants. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  // Handle plant selection from search results
  const handlePlantSelect = (plant) => {
    setPlantName(plant.common_name);
    // Clear search results
    setPlantsList([]);
    setSearchQuery("");
  };

  // Handle form submission
  const handleSubmit = async () => {
    if (!selectedFile && !plantName) {
      setError("Please upload an image or enter a plant name.");
      return;
    }

    setLoading(true);
    setError(null);
    
    try {
      let response;
      
      if (selectedFile) {
        // Convert image to base64 for Google Vision API
        const reader = new FileReader();
        reader.readAsDataURL(selectedFile);
        
        reader.onloadend = async () => {
          try {
            // Extract base64 data (remove data:image/jpeg;base64, prefix)
            const base64Image = reader.result.split(',')[1];
            
            // Call Google Vision API instead of previous plant API
            response = await axios.post("http://localhost:8000/api/google-identify", {
              image: base64Image
            });
            
            if (response && response.data) {
              // Transform the Google API response to match the format expected by the UI
              const googleResult = response.data;
              
              if (googleResult.plantDetails && googleResult.plantDetails.bestMatch) {
                const bestMatch = googleResult.plantDetails.bestMatch;
                
                // Create a transformed result that matches the expected plant_info structure
                const transformedResult = {
                  plant_info: {
                    common_name: bestMatch.name,
                    scientific_name: bestMatch.scientificName ? [bestMatch.scientificName] : [],
                    default_image: null, // Google API doesn't provide images
                    description: bestMatch.description || `Identified as ${bestMatch.name} with ${Math.round(bestMatch.confidence * 100)}% confidence`
                  }
                };
                
                // Add care tips if available
                if (googleResult.additionalInfo) {
                  transformedResult.treatment = {
                    treatment: googleResult.additionalInfo.careInfo || "No specific care information available.",
                    prevention: googleResult.additionalInfo.uses || []
                  };
                }
                
                setResults(transformedResult);
              } else {
                setResults({
                  plant_info: {
                    common_name: "Unknown Plant",
                    scientific_name: [],
                    description: "Could not identify the plant with sufficient confidence."
                  }
                });
              }
            }
          } catch (err) {
            console.error("Error identifying plant:", err);
            setError("Failed to analyze image. Please try again.");
          } finally {
            setLoading(false);
          }
        };
      } else if (plantName) {
        // If only plant name is provided, search using Google Knowledge Graph
        response = await axios.post(`http://localhost:8000/api/google-search`, {
          query: plantName
        });
        
        if (response && response.data && response.data.results) {
          // Transform the results to match the expected format
          const plants = response.data.results.map((plant, index) => ({
            id: index,
            common_name: plant.name,
            scientific_name: plant.scientificName ? [plant.scientificName] : [],
            description: plant.description || "",
            default_image: plant.image ? {
              medium_url: plant.image
            } : null
          }));
          
          setResults({ data: plants });
          setLoading(false);
        }
      }
    } catch (err) {
      console.error("Error detecting crop:", err);
      setError("Failed to analyze. Please try again.");
      setLoading(false);
    }
  };

  // Reset form
  const handleReset = () => {
    setSelectedFile(null);
    setPreview(null);
    setPlantName("");
    setResults(null);
    setError(null);
    setPlantsList([]);
    setSearchQuery("");
  };

  return (
    <div className="crop-detection-container">
      <div className="page-header">
        <h1>🌿 Crop Identification</h1>
        <p>Identify plants and get detailed information about them</p>
      </div>

      <div className="detection-panel">
        <div className="input-section">
          <div className="upload-section">
            <h3>Upload Image</h3>
            {preview ? (
              <div className="preview-container">
                <img src={preview} alt="Preview" className="image-preview" />
                <button className="reset-btn" onClick={() => { setSelectedFile(null); setPreview(null); }}>
                  ❌
                </button>
              </div>
            ) : (
              <>
                <div className="upload-options">
                  <div className="file-input-container">
                    <input 
                      type="file" 
                      accept="image/*" 
                      onChange={handleFileChange} 
                      id="file-input" 
                      className="file-input"
                    />
                    <label htmlFor="file-input" className="file-input-label">
                      Choose File
                    </label>
                  </div>
                  
                  <button className="camera-btn" onClick={startCamera}>
                    📷 Take Photo
                  </button>
                </div>
                
                {isCameraOn && (
                  <div className="camera-section">
                    <video 
                      ref={videoRef} 
                      autoPlay 
                      className="camera-feed"
                    ></video>
                    <canvas ref={canvasRef} style={{ display: "none" }}></canvas>
                    <div className="camera-controls">
                      <button onClick={capturePhoto} className="capture-btn">
                        📸 Capture
                      </button>
                      <button onClick={stopCamera} className="stop-btn">
                        ❌ Cancel
                      </button>
                    </div>
                  </div>
                )}
              </>
            )}
          </div>

          <div className="name-search-section">
            <h3>Or Search by Name</h3>
            <div className="search-container">
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Type plant name..."
                className="search-input"
              />
              <button 
                onClick={() => searchPlants(searchQuery)}
                disabled={!searchQuery || loading}
                className="search-btn"
              >
                🔍 Search
              </button>
            </div>

            {plantsList.length > 0 && (
              <div className="search-results">
                <h4>Search Results:</h4>
                <ul className="plants-list">
                  {plantsList.map((plant) => (
                    <li 
                      key={plant.id} 
                      onClick={() => handlePlantSelect(plant)}
                      className="plant-item"
                    >
                      {plant.default_image && (
                        <img 
                          src={plant.default_image.thumbnail} 
                          alt={plant.common_name} 
                          className="plant-thumbnail"
                        />
                      )}
                      <div className="plant-info">
                        <span className="plant-name">{plant.common_name}</span>
                        <span className="plant-scientific">{plant.scientific_name?.[0]}</span>
                      </div>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {plantName && (
              <div className="selected-plant">
                <p>Selected: <strong>{plantName}</strong></p>
              </div>
            )}
          </div>
        </div>

        <div className="submit-section">
          {error && <div className="error-message">{error}</div>}
          <div className="action-buttons">
            <button 
              onClick={handleSubmit} 
              disabled={loading || (!selectedFile && !plantName)} 
              className="submit-btn"
            >
              {loading ? "Processing..." : "Identify Plant"}
            </button>
            <button onClick={handleReset} className="reset-btn">Reset</button>
          </div>
          <div className="api-badge">
            Powered by Google Vision AI
          </div>
        </div>
      </div>

      {results && (
        <div className="results-section">
          <h2>Results</h2>
          
          {results.plant_info ? (
            // Display results from image upload with plant_name
            <div className="plant-result">
              <h3>{results.plant_info.common_name}</h3>
              
              {results.plant_info.default_image && (
                <img 
                  src={results.plant_info.default_image.medium_url} 
                  alt={results.plant_info.common_name}
                  className="result-image"
                />
              )}
              
              <div className="plant-details">
                <p><strong>Scientific Name:</strong> {results.plant_info.scientific_name?.[0] || "Not available"}</p>
                
                {results.plant_info.description && (
                  <p><strong>Description:</strong> {results.plant_info.description}</p>
                )}
                
                {results.plant_info.other_name && (
                  <p><strong>Other Names:</strong> {results.plant_info.other_name.join(", ")}</p>
                )}
                
                {results.plant_info.cycle && (
                  <p><strong>Cycle:</strong> {results.plant_info.cycle}</p>
                )}
                
                {results.plant_info.watering && (
                  <p><strong>Watering:</strong> {results.plant_info.watering}</p>
                )}
                
                {results.plant_info.sunlight && (
                  <p><strong>Sunlight:</strong> {results.plant_info.sunlight.join(", ")}</p>
                )}
              </div>
              
              {results.treatment && (
                <div className="treatment-section">
                  <h4>Care Tips</h4>
                  <p>{results.treatment.treatment}</p>
                  
                  {results.treatment.prevention && results.treatment.prevention.length > 0 && (
                    <>
                      <h4>Common Uses</h4>
                      <ul>
                        {results.treatment.prevention.map((tip, index) => (
                          <li key={index}>{tip}</li>
                        ))}
                      </ul>
                    </>
                  )}
                </div>
              )}
            </div>
          ) : results.data ? (
            // Display results from plant search
            <div className="search-results-list">
              {results.data.map((plant) => (
                <div key={plant.id} className="plant-card">
                  {plant.default_image && (
                    <img 
                      src={plant.default_image.medium_url} 
                      alt={plant.common_name}
                      className="plant-card-image"
                    />
                  )}
                  
                  <div className="plant-card-content">
                    <h3>{plant.common_name}</h3>
                    {plant.scientific_name && plant.scientific_name[0] && (
                      <p><strong>Scientific Name:</strong> {plant.scientific_name[0]}</p>
                    )}
                    
                    {plant.description && (
                      <p>{plant.description}</p>
                    )}
                    
                    {/* Button removed as Google API doesn't provide detail endpoints */}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            // Fallback for other response formats
            <div className="generic-result">
              <p>Plant information retrieved. See details below:</p>
              <pre>{JSON.stringify(results, null, 2)}</pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default CropDetection;