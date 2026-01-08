import os
import tempfile
from fastapi import APIRouter, Body, HTTPException, File, UploadFile, Form
import logging
import base64

# Import the apple disease predictor
from .apple_disease import predict_apple_disease

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router for API endpoints
router = APIRouter(prefix="/api/apple", tags=["Apple Disease API"])

@router.post("/predict")
async def predict_apple_disease_endpoint(
    file: UploadFile = File(...),
    top_k: int = Form(3)
):
    """
    Predict Apple leaf disease from an uploaded image.
    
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
        result = predict_apple_disease(image_path=temp_path, top_k=top_k)
        
        # Clean up the temporary file
        os.unlink(temp_path)
        
        # Add filename to result
        result["filename"] = file.filename
        
        return result
    
    except Exception as e:
        logger.error(f"Error during Apple disease prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/predict-base64")
async def predict_apple_disease_base64(data: dict = Body(...)):
    """
    Predict Apple leaf disease from a base64-encoded image.
    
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
        result = predict_apple_disease(image_path=temp_path, top_k=top_k)
        
        # Clean up the temporary file
        os.unlink(temp_path)
        
        return result
    
    except Exception as e:
        logger.error(f"Error during Apple disease prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/info")
async def apple_disease_info():
    """
    Get information about the supported Apple diseases.
    
    Returns:
    - Information about the supported diseases and their treatments
    """
    disease_info = {
        "Apple_cedar_rust": {
            "description": "Cedar apple rust is a fungal disease that affects apple trees and is caused by Gymnosporangium juniperi-virginianae. It appears as bright orange or yellow spots on the leaves and fruit.",
            "symptoms": [
                "Bright orange-yellow spots on leaves and fruit",
                "Raised, rusty-looking spots often with small, black, fungal bodies",
                "Leaf drop in severe cases"
            ],
            "treatment": "Apply fungicide containing myclobutanil, propiconazole, or thiophanate-methyl when the leaves start to emerge in spring."
        },
        "Apple_black_rot": {
            "description": "Black rot is a fungal disease caused by Botryosphaeria obtusa that affects apple trees. It can cause fruit rot, leaf spots, and cankers on branches.",
            "symptoms": [
                "Circular leaf spots with purple margins and brown centers",
                "Rotting fruit with dark, sunken lesions",
                "Cankers on branches with dead, sunken areas"
            ],
            "treatment": "Prune out diseased branches and remove mummified fruit. Apply fungicides like captan or myclobutanil during the growing season."
        },
        "Apple_scab": {
            "description": "Apple scab is a common fungal disease caused by Venturia inaequalis. It affects leaves, fruit, and sometimes twigs, causing dark, scabby lesions.",
            "symptoms": [
                "Olive-green to brown, velvety spots on leaves",
                "Dark, scabby lesions on fruit",
                "Severe leaf drop in untreated cases"
            ],
            "treatment": "Apply fungicides containing captan, myclobutanil, or thiophanate-methyl at 7-14 day intervals during rainy periods."
        }
    }
    
    return {
        "name": "Apple Leaf Disease Detection",
        "description": "API for detecting diseases in apple leaves using image analysis",
        "supported_diseases": disease_info
    }

# Function to add these routes to the main FastAPI app
def setup_apple_api_routes(app):
    app.include_router(router)