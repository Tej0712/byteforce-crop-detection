import os
import tempfile
from fastapi import APIRouter, Body, HTTPException, File, UploadFile, Form
import logging
import base64

# Import the soybean disease predictor
from .soybean_disease import predict_soybean_disease

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router for API endpoints
router = APIRouter(prefix="/api/soybean", tags=["Soybean Disease API"])

@router.post("/predict")
async def predict_soybean_disease_endpoint(
    file: UploadFile = File(...),
    top_k: int = Form(3)
):
    """
    Predict Soybean leaf disease from an uploaded image.
    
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
        result = predict_soybean_disease(image_path=temp_path, top_k=top_k)
        
        # Clean up the temporary file
        os.unlink(temp_path)
        
        # Add filename to result
        result["filename"] = file.filename
        
        return result
    
    except Exception as e:
        logger.error(f"Error during Soybean disease prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/predict-base64")
async def predict_soybean_disease_base64(data: dict = Body(...)):
    """
    Predict Soybean leaf disease from a base64-encoded image.
    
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
        result = predict_soybean_disease(image_path=temp_path, top_k=top_k)
        
        # Clean up the temporary file
        os.unlink(temp_path)
        
        return result
    
    except Exception as e:
        logger.error(f"Error during Soybean disease prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/info")
async def soybean_disease_info():
    """
    Get information about the supported Soybean diseases.
    
    Returns:
    - Information about the supported diseases and their treatments
    """
    disease_info = {
        "Yellow Mosaic": {
            "description": "Soybean Yellow Mosaic is a viral disease caused by Mungbean Yellow Mosaic Virus (MYMV) transmitted by whiteflies. It appears as bright yellow mosaic patterns on leaves.",
            "symptoms": [
                "Yellow mosaic pattern on leaves",
                "Stunted plant growth",
                "Reduced pod formation",
                "Delayed maturity"
            ],
            "treatment": "There is no direct cure for viral diseases like Yellow Mosaic. Remove and destroy infected plants to prevent spread. Apply insecticides to control whitefly vectors."
        },
        "Sudden Death Syndrome": {
            "description": "Sudden Death Syndrome (SDS) is caused by the soil-borne fungus Fusarium virguliforme. It typically appears in mid to late reproductive growth stages.",
            "symptoms": [
                "Interveinal chlorosis and necrosis of leaves",
                "Leaves drop while petioles remain attached",
                "Blue-green sporulation on roots",
                "Root rot"
            ],
            "treatment": "No effective in-season treatments exist. Management is primarily preventative. Once symptoms appear, focus on preventing spread and planning for next season."
        },
        "Bacterial Pustule": {
            "description": "Bacterial Pustule is caused by the bacterium Xanthomonas axonopodis pv. glycines. It appears as small, raised pustules on leaf surfaces.",
            "symptoms": [
                "Small yellow-green spots with raised centers",
                "Tiny pustules on leaf undersides",
                "Leaves become ragged as pustules enlarge",
                "Brown spots with yellow halos"
            ],
            "treatment": "Apply copper-based bactericides early in the infection cycle. In severe cases, certain antibiotics may be recommended by agricultural specialists."
        },
        "Rust": {
            "description": "Soybean Rust is caused by Phakopsora pachyrhizi fungus. It can cause significant yield losses if left untreated.",
            "symptoms": [
                "Small, brown or rust-colored spots on leaves",
                "Lesions concentrated on lower leaves initially",
                "Pustules that release spores on leaf undersides",
                "Premature defoliation in severe cases"
            ],
            "treatment": "Apply appropriate fungicides like triazoles or strobilurins when symptoms first appear. Timing is critical for effective control."
        }
    }
    
    return {
        "name": "Soybean Leaf Disease Detection",
        "description": "API for detecting diseases in soybean leaves using image analysis",
        "supported_diseases": disease_info
    }

# Function to add these routes to the main FastAPI app
def setup_soybean_api_routes(app):
    app.include_router(router)