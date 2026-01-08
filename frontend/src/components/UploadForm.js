import React, { useState, useRef, useCallback, useEffect } from "react";
import { useDropzone } from "react-dropzone";
import axios from "axios";
import "../styles/UploadForm.css";

const UploadForm = ({ onPrediction }) => {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [rotation, setRotation] = useState(0);
  const [useEnsemble, setUseEnsemble] = useState(true);
  const [modelName, setModelName] = useState("");
  const [availableModels, setAvailableModels] = useState([]);
  const fileInputRef = useRef(null);

  // Fetch available models when component mounts
  useEffect(() => {
    const fetchModels = async () => {
      try {
        const response = await axios.get("http://localhost:8000/models");
        if (response.data && response.data.models) {
          setAvailableModels(response.data.models);
          if (response.data.models.length > 0) {
            setModelName(response.data.models[0]);
          }
        }
      } catch (error) {
        console.error("Error fetching models:", error);
      }
    };
    
    fetchModels();
  }, []);

  const onDrop = useCallback((acceptedFiles) => {
    const selectedFile = acceptedFiles[0];
    if (selectedFile) {
      handleFileSelection(selectedFile);
    }
  }, []);
  
  // Separate function to handle the file selection logic
  const handleFileSelection = (selectedFile) => {
    setFile(selectedFile);
    setRotation(0); // Reset rotation for new image
    
    const reader = new FileReader();
    reader.onloadend = () => {
      setPreview(reader.result);
    };
    reader.readAsDataURL(selectedFile);
    
    // Clear any previous errors
    setError(null);
  };
  
  // This handles the regular file input change
  const handleFileInputChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      handleFileSelection(selectedFile);
    }
  };
  
  const { getRootProps, getInputProps, isDragActive } = useDropzone({ 
    onDrop,
    accept: {
      'image/*': ['.jpeg', '.jpg', '.png', '.gif']
    },
    maxFiles: 1
  });

  const handleRotateImage = () => {
    setRotation((prevRotation) => (prevRotation + 90) % 360);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) {
      setError("Please upload an image first!");
      return;
    }

    setLoading(true);
    setError(null);
    
    // If we have rotation, we need to create a new file with the rotated image
    let fileToUpload = file;
    if (rotation !== 0 && preview) {
      // Create a canvas to draw the rotated image
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d');
      const img = new Image();
      
      img.onload = () => {
        // Set proper canvas dimensions for the rotation
        if (rotation === 90 || rotation === 270) {
          canvas.width = img.height;
          canvas.height = img.width;
        } else {
          canvas.width = img.width;
          canvas.height = img.height;
        }
        
        // Translate and rotate
        ctx.translate(canvas.width / 2, canvas.height / 2);
        ctx.rotate((rotation * Math.PI) / 180);
        ctx.drawImage(img, -img.width / 2, -img.height / 2);
        
        // Convert canvas to blob and upload
        canvas.toBlob(async (blob) => {
          const rotatedFile = new File([blob], file.name, { type: 'image/jpeg' });
          await uploadFile(rotatedFile);
        }, 'image/jpeg');
      };
      
      img.src = preview;
    } else {
      // If no rotation, use the original file
      await uploadFile(fileToUpload);
    }
  };
  
  const uploadFile = async (fileToUpload) => {
    const formData = new FormData();
    formData.append("file", fileToUpload);
    formData.append("ensemble", useEnsemble.toString());
    
    // Add model name if ensemble is disabled
    if (!useEnsemble && modelName) {
      formData.append("model", modelName);
    }
    
    // Add ensemble method (default: averaging)
    formData.append("ensemble_method", "averaging");
    
    try {
      // Use the correct endpoint for your FastAPI backend
      const response = await axios.post("http://localhost:8000/predict", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      
      // Process the response
      const processedResult = processApiResponse(response.data);
      
      // Save result to localStorage for history
      const historyItem = {
        ...processedResult,
        imagePreview: preview,
        timestamp: new Date().toISOString()
      };
      
      const savedHistory = localStorage.getItem('analysisHistory');
      let history = savedHistory ? JSON.parse(savedHistory) : [];
      history.unshift(historyItem); // Add to beginning of array
      
      // Limit history to 20 items
      if (history.length > 20) {
        history = history.slice(0, 20);
      }
      
      localStorage.setItem('analysisHistory', JSON.stringify(history));
      
      // Pass prediction to parent
      onPrediction(processedResult);
    } catch (error) {
      console.error("Error uploading file:", error);
      setError(error.response?.data?.detail || "Error processing the image. Please try again.");
    } finally {
      setLoading(false);
    }
  };
  
  // Process the API response to match the format expected by the frontend
  const processApiResponse = (apiResponse) => {
    console.log("API Response:", apiResponse); // For debugging
    
    // Get the top prediction from ensemble prediction or individual predictions
    let topPrediction = null;
    
    if (apiResponse.ensemble_prediction && apiResponse.ensemble_prediction.length > 0) {
      topPrediction = apiResponse.ensemble_prediction[0];
    } else if (apiResponse.predictions && apiResponse.predictions.length > 0) {
      topPrediction = apiResponse.predictions[0];
    }
    
    if (!topPrediction) {
      return {
        filename: apiResponse.filename || file.name,
        disease: "Unknown",
        description: "Could not determine crop disease.",
        treatment: "No treatment information available.",
        confidence: 0
      };
    }
    
    // Format the treatment information
    const treatmentInfo = apiResponse.treatment || {};
    
    return {
      filename: apiResponse.filename || file.name,
      disease: topPrediction.class_name,
      description: `Detected ${topPrediction.class_name} with ${topPrediction.confidence} confidence.`,
      treatment: treatmentInfo.treatment || "No specific treatment information available.",
      confidence: topPrediction.probability || parseFloat(topPrediction.confidence) / 100,
      allPredictions: apiResponse.ensemble_prediction || apiResponse.predictions || [],
      treatmentDetails: {
        treatment: treatmentInfo.treatment || "No treatment information available.",
        prevention: treatmentInfo.prevention || []
      }
    };
  };

  const handleReset = () => {
    setFile(null);
    setPreview(null);
    setError(null);
    setRotation(0);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
    onPrediction(null); // Clear any previous prediction
  };

  return (
    <div className="upload-form">
      <div 
        {...getRootProps()} 
        className={`dropzone ${isDragActive ? 'active' : ''} ${preview ? 'has-preview' : ''}`}
      >
        <input {...getInputProps()} />
        {
          preview ? (
            <div className="preview-container">
              <img 
                src={preview} 
                alt="Preview" 
                className="image-preview" 
                style={{ transform: `rotate(${rotation}deg)` }}
              />
            </div>
          ) : (
            isDragActive ? 
              <p>Drop the image here...</p> : 
              <div>
                <p className="dropzone-title">Analyze crop health with AI</p>
                <p>Drag and drop a crop image here, or click to select files</p>
                <div className="dropzone-icon">🌿</div>
              </div>
          )
        }
      </div>
      
      {/* Separate file input button for users who prefer that */}
      <div className="file-input-container">
        <input 
          type="file" 
          accept="image/*" 
          onChange={handleFileInputChange} 
          ref={fileInputRef}
          className="file-input"
          id="file-input"
        />
        <label htmlFor="file-input" className="file-input-label">
          Select File
        </label>
      </div>
      
      {/* Model selection options */}
      <div className="model-selection">
        <div className="ensemble-toggle">
          <label>
            <input
              type="checkbox"
              checked={useEnsemble}
              onChange={() => setUseEnsemble(!useEnsemble)}
            />
            Use ensemble prediction (more accurate)
          </label>
        </div>
        
        {!useEnsemble && availableModels.length > 0 && (
          <div className="model-dropdown">
            <label>
              Select Model:
              <select 
                value={modelName} 
                onChange={(e) => setModelName(e.target.value)}
              >
                {availableModels.map(model => (
                  <option key={model} value={model}>{model}</option>
                ))}
              </select>
            </label>
          </div>
        )}
      </div>
      
      {preview && (
        <div className="image-tools">
          <button type="button" onClick={handleRotateImage} className="tool-btn">
            <span role="img" aria-label="Rotate">🔄</span> Rotate
          </button>
          <button type="button" onClick={handleReset} className="tool-btn">
            <span role="img" aria-label="Reset">❌</span> Reset
          </button>
        </div>
      )}
      
      {error && <div className="error-message">{error}</div>}
      
      <button 
        onClick={handleSubmit} 
        disabled={loading || !file} 
        className={`submit-btn ${loading || !file ? 'disabled' : ''}`}
      >
        {loading ? "Analyzing..." : "Detect Disease"}
      </button>
      
      <div className="form-helper">
        <p>
          <strong>Best practices:</strong> Take clear photos of the affected parts of your crops 
          for the most accurate disease detection.
        </p>
      </div>
    </div>
  );
};

export default UploadForm;