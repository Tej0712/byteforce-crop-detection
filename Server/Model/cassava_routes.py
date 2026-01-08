import os
import tempfile
from fastapi import APIRouter, Body, HTTPException, File, UploadFile, Form
import logging
import base64

# Import the cassava disease predictor
from .cassava_disease import predict_cassava_disease

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router for API endpoints
router = APIRouter(prefix="/api/cassava", tags=["Cassava Disease API"])

@router.post("/predict")
async def predict_cassava_disease_endpoint(
    file: UploadFile = File(...),
    top_k: int = Form(3)
):
    """
    Predict Cassava leaf disease from an uploaded image.
    
    Parameters:
    - file: The image file
    - top_k: Number of top predictions to return
    
    Returns:
    - Prediction results with disease information and treatment recommendations
    """
    # Check file type
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are supported")
    
    try:
        # Read the uploaded file
        content = await file.read()
        
        # Create a temporary file for image processing
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
            temp_file.write(content)
            temp_path = temp_file.name
        
        # Make prediction
        result = predict_cassava_disease(image_path=temp_path, top_k=top_k)
        
        # Clean up the temporary file
        os.unlink(temp_path)
        
        # Add filename to result
        result["filename"] = file.filename
        
        return result
    
    except Exception as e:
        logger.error(f"Error during Cassava disease prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/predict-base64")
async def predict_cassava_disease_base64(data: dict = Body(...)):
    """
    Predict Cassava leaf disease from a base64-encoded image.
    
    Parameters:
    - data: Dictionary containing base64-encoded image data
    
    Returns:
    - Prediction results with disease information and treatment recommendations
    """
    if "image" not in data:
        raise HTTPException(status_code=400, detail="Image data missing")
    
    try:
        # Decode base64 image
        image_content = base64.b64decode(data["image"])
        
        # Create a temporary file for image processing
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
            temp_file.write(image_content)
            temp_path = temp_file.name
        
        # Make prediction
        top_k = data.get("top_k", 3)
        result = predict_cassava_disease(image_path=temp_path, top_k=top_k)
        
        # Clean up the temporary file
        os.unlink(temp_path)
        
        return result
    
    except Exception as e:
        logger.error(f"Error during Cassava disease prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/info")
async def cassava_disease_info():
    """
    Get information about the supported Cassava diseases.
    
    Returns:
    - Information about the supported diseases and their treatments
    """
    disease_info = {
        "cbb": {
            "description": "Cassava Bacterial Blight (CBB) is caused by Xanthomonas axonopodis pv. manihotis. It is one of the most devastating bacterial diseases of cassava.",
            "symptoms": [
                "Water-soaked angular leaf spots",
                "Leaf wilting and blight",
                "Gum exudation on stems and petioles",
                "Stem die-back and plant death in severe cases"
            ],
            "treatment": "Remove and destroy infected plants. Apply copper-based bactericides or antibiotics like streptomycin sulfate according to local agricultural guidelines."
        },
        "cbsd": {
            "description": "Cassava Brown Streak Disease (CBSD) is caused by Cassava brown streak virus (CBSV) and Ugandan cassava brown streak virus (UCBSV). It affects both leaves and storage roots.",
            "symptoms": [
                "Chlorosis along leaf veins, creating a feathery pattern",
                "Brown streaks on stems",
                "Brown, corky necrosis in storage roots",
                "Root constrictions and malformations"
            ],
            "treatment": "Currently no chemical treatment exists. Remove and destroy infected plants to prevent spread."
        },
        "cgm": {
            "description": "Cassava Green Mite (CGM) damage is caused by Mononychellus tanajoa. These mites feed on the underside of young leaves, causing significant yield losses.",
            "symptoms": [
                "Yellow mottling on upper leaf surface",
                "Reduced leaf size and deformation",
                "Stunted plant growth",
                "Leaf bronzing in severe infestations"
            ],
            "treatment": "Apply miticides such as abamectin or spiromesifen. Alternatively, release predatory mites as biological control."
        },
        "cmd": {
            "description": "Cassava Mosaic Disease (CMD) is caused by several species of geminiviruses. It is transmitted by whiteflies and through infected cuttings.",
            "symptoms": [
                "Mosaic pattern of yellow/white and green areas on leaves",
                "Leaf distortion and reduction in size",
                "Stunted growth",
                "Reduced root yield"
            ],
            "treatment": "No chemical cure exists. Remove and destroy infected plants. Control whitefly vectors with appropriate insecticides."
        },
        "healthy": {
            "description": "Healthy cassava plants show normal growth patterns with no signs of disease or pest infestation.",
            "symptoms": [
                "Vibrant green leaves with normal development",
                "No discoloration, spots, or deformities",
                "Vigorous stem growth",
                "Normal root development"
            ],
            "treatment": "No treatment needed. Continue regular care practices."
        }
    }
    
    return {
        "name": "Cassava Leaf Disease Detection",
        "description": "API for detecting diseases in cassava leaves using image analysis",
        "supported_diseases": disease_info
    }

# Function to add these routes to the main FastAPI app
def setup_cassava_api_routes(app):
    app.include_router(router)