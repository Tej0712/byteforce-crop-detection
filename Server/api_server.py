import os
import io
import sys
import logging
import json
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from Model.plantnet_routes import setup_google_api_routes
from Model.apple_routes import setup_apple_api_routes
from Model.soybean_routes import setup_soybean_api_routes
from Model.tomato_routes import setup_tomato_api_routes
from Model.corn_routes import setup_corn_api_routes
from Model.cassava_routes import setup_cassava_api_routes
# Import the new Gemini routes
from Model.gemini_routes import setup_gemini_api_routes

from fastapi.responses import JSONResponse
from typing import Optional
from PIL import Image
import uvicorn
import tempfile

# Add Model directory to path to avoid import conflicts
MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Model")
if MODEL_DIR not in sys.path:
    sys.path.insert(0, MODEL_DIR)  # Insert at beginning to prioritize

# Don't import with "Model." prefix since we've added the directory to the path
import predict

# Set up logging
logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Crop Disease Detection API",
    description="API for detecting crop diseases from images",
    version="1.0.0"
)

# Add CORS middleware to allow requests from your React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    
)

# Set up Google API routes
setup_google_api_routes(app)
#Apple route
setup_apple_api_routes(app)
#Soybean Route
setup_soybean_api_routes(app)
#corn route
setup_corn_api_routes(app)
#Cassava Route
setup_cassava_api_routes(app)
#tomato
setup_tomato_api_routes(app)
# Set up Gemini API routes
setup_gemini_api_routes(app)

# Path to models
models_dir = os.path.join(MODEL_DIR, "models")

# Initialize predictor
predictor = None

@app.on_event("startup")
async def startup_event():
    """Initialize the predictor on startup."""
    global predictor
    try:
        # Use the imported predict module directly
        predictor = predict.EnsemblePredictor(models_dir)
        logger.info(f"Loaded {len(predictor.models)} models for prediction")
    except Exception as e:
        logger.error(f"Error initializing predictor: {e}")

@app.get("/")
async def read_root():
    """Root endpoint."""
    return {
        "message": "Crop Disease Detection API running",
        "docs": "/docs",
        "endpoints": {
            "predict": "/predict - Upload an image for disease detection",
            "models": "/models - List available models",
            "gemini": "/api/gemini/analyze - Get AI-powered analysis for crop diseases"
        }
    }

@app.get("/models")
async def get_models():
    """Get list of available models."""
    if not predictor:
        raise HTTPException(status_code=500, detail="Predictor not initialized")
    
    return {"models": list(predictor.models.keys())}

@app.get("/classes/{model_name}")
async def get_classes(model_name: str):
    """Get list of classes for a specific model."""
    if not predictor:
        raise HTTPException(status_code=500, detail="Predictor not initialized")
    
    if model_name not in predictor.models:
        raise HTTPException(status_code=404, detail=f"Model {model_name} not found")
    
    return {"classes": predictor.class_names.get(model_name, [])}

@app.post("/predict")
async def predict_disease(
    file: UploadFile = File(...),
    model: Optional[str] = Form(None),
    ensemble: bool = Form(True),
    ensemble_method: str = Form("averaging"),
    top_k: int = Form(3)
):
    """
    Predict crop disease from an uploaded image.
    
    - file: The image file
    - model: The model to use (if ensemble=False)
    - ensemble: Whether to use ensemble prediction
    - ensemble_method: The ensemble method to use (averaging or voting)
    - top_k: Number of top predictions to return
    """
    if not predictor:
        raise HTTPException(status_code=500, detail="Predictor not initialized")
    
    # Check file type
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are supported")
    
    try:
        # Read and save the uploaded file temporarily
        content = await file.read()
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
            temp_file.write(content)
            temp_path = temp_file.name
        
        # Make prediction
        if ensemble:
            result = predictor.predict_ensemble(temp_path, top_k, ensemble_method)
        else:
            if not model or model not in predictor.models:
                available_models = list(predictor.models.keys())
                if not available_models:
                    raise HTTPException(status_code=500, detail="No models available for prediction")
                model = available_models[0]
            
            # Preprocess image
            image_tensor = predictor.preprocess_image(temp_path)
            
            # Make prediction
            predictions = predictor.predict_single_model(model, image_tensor, top_k)
            
            result = {
                "filename": file.filename,
                "model_used": model,
                "predictions": predictions
            }
        
        # Clean up
        os.unlink(temp_path)
        
        # Add basic treatment suggestions based on disease name
        top_disease = None
        if ensemble and result.get("ensemble_prediction"):
            top_disease = result["ensemble_prediction"][0]["class_name"]
        elif result.get("predictions"):
            top_disease = result["predictions"][0]["class_name"]
        
        # Add treatment recommendations
        if top_disease:
            result["treatment"] = get_treatment_recommendation(top_disease)
        
        return result
    
    except Exception as e:
        logger.error(f"Error during prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def get_treatment_recommendation(disease_name):
    """Get treatment recommendation for a disease."""
    # Add your own disease-specific treatments here
    treatments = {
        "Healthy": {
            "treatment": "No treatment needed. Continue regular care practices.",
            "prevention": [
                "Regular monitoring for early disease detection",
                "Proper irrigation and nutrition",
                "Crop rotation",
                "Use of disease-resistant varieties"
            ]
        },
        "Common_Rust": {
            "treatment": "Apply fungicide with active ingredients like azoxystrobin, pyraclostrobin, or propiconazole.",
            "prevention": [
                "Plant resistant varieties",
                "Rotate crops",
                "Improve air circulation",
                "Remove infected plant debris"
            ]
        },
        "Gray_Leaf_Spot": {
            "treatment": "Apply appropriate fungicides like azoxystrobin, pyraclostrobin, or propiconazole.",
            "prevention": [
                "Crop rotation with non-host crops",
                "Proper field drainage",
                "Resistant hybrids",
                "Proper spacing for air circulation"
            ]
        }
    }
    
    # Default treatment for unknown diseases
    default_treatment = {
        "treatment": "Consult with a local agricultural extension service for specific treatment recommendations.",
        "prevention": [
            "Crop rotation",
            "Use disease-resistant varieties",
            "Proper plant spacing for good air circulation",
            "Avoid overhead irrigation",
            "Remove and destroy infected plant material"
        ]
    }
    
    # Check for exact match first
    if disease_name in treatments:
        return treatments[disease_name]
    
    # Check for partial matches (useful for diseases with different naming conventions)
    for key, value in treatments.items():
        if key.lower() in disease_name.lower() or disease_name.lower() in key.lower():
            return value
    
    # Return default if no match
    return default_treatment

if __name__ == "__main__":
    # Run the FastAPI server
    uvicorn.run("api_server:app", host="0.0.0.0", port=8000, reload=False)