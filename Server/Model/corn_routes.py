import os
import tempfile
from fastapi import APIRouter, Body, HTTPException, File, UploadFile, Form
import logging
import base64

# Import the corn disease predictor
from .corn_disease import predict_corn_disease

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/corn", tags=["Corn Disease API"])

@router.post("/predict")
async def predict_corn_disease_endpoint(
    file: UploadFile = File(...),
    top_k: int = Form(3)
):
    """Predict Corn leaf disease from an uploaded image."""
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are supported")
    
    try:
        content = await file.read()
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
            temp_file.write(content)
            temp_path = temp_file.name
        
            predictions = predict_corn_disease(image_path=temp_path, top_k=top_k)
            os.unlink(temp_path)

            result = {
                "predictions": predictions,
                "filename": file.filename
            }

            return result
    
    except Exception as e:
        logger.error(f"Error during Corn disease prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/predict-base64")
async def predict_corn_disease_base64(data: dict = Body(...)):
    """Predict Corn leaf disease from a base64-encoded image."""
    if "image" not in data:
        raise HTTPException(status_code=400, detail="Image data missing")
    
    try:
        image_content = base64.b64decode(data["image"])
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
            temp_file.write(image_content)
            temp_path = temp_file.name
        
        top_k = data.get("top_k", 3)
        result = predict_corn_disease(image_path=temp_path, top_k=top_k)
        
        os.unlink(temp_path)
        return result
    
    except Exception as e:
        logger.error(f"Error during Corn disease prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/info")
async def corn_disease_info():
    """Get information about the supported Corn diseases."""
    disease_info = {
        "Cercospora_Leaf_Spot": {
            "description": "Fungal disease causing purple to brown spots on leaves.",
            "symptoms": ["Purple-brown spots on leaves", "Leaf yellowing", "Defoliation"],
        },
        "Common_Rust": {
            "description": "Fungal disease causing rust-colored pustules on leaves.",
            "symptoms": ["Rusty pustules on leaves", "Reduced photosynthesis", "Stunted growth"],
        },
        "Healthy": {
            "description": "No disease symptoms observed.",
            "symptoms": [],
        },
        "Northern_Leaf_Blight": {
            "description": "Fungal disease causing long, cigar-shaped grayish lesions on leaves.",
            "symptoms": ["Gray lesions", "Leaf wilting", "Reduced crop yield"],
        }
    }
    
    return {
        "name": "Corn Leaf Disease Detection",
        "description": "API for detecting diseases in corn leaves using image analysis",
        "supported_diseases": disease_info
    }

# Function to setup routes
def setup_corn_api_routes(app):
    app.include_router(router)

import os
import tempfile
from fastapi import APIRouter, Body, HTTPException, File, UploadFile, Form
import logging
import base64

# Import the corn disease predictor
from .corn_disease import predict_corn_disease

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router for API endpoints
router = APIRouter(prefix="/api/corn", tags=["Corn Disease API"])

@router.post("/predict")
async def predict_corn_disease_endpoint(
    file: UploadFile = File(...),
    top_k: int = Form(3)
):
    """
    Predict Corn leaf disease from an uploaded image.
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are supported")

    try:
        content = await file.read()

        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
            temp_file.write(content)
            temp_path = temp_file.name

        result = predict_corn_disease(image_path=temp_path, top_k=top_k)

        os.unlink(temp_path)

        result["filename"] = file.filename
        return result

    except Exception as e:
        logger.error(f"Error during Corn disease prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/predict-base64")
async def predict_corn_disease_base64(data: dict = Body(...)):
    """
    Predict Corn leaf disease from a base64-encoded image.
    """
    if "image" not in data:
        raise HTTPException(status_code=400, detail="Image data missing")

    try:
        image_content = base64.b64decode(data["image"])

        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
            temp_file.write(image_content)
            temp_path = temp_file.name

        top_k = data.get("top_k", 3)
        result = predict_corn_disease(image_path=temp_path, top_k=top_k)

        os.unlink(temp_path)

        return result

    except Exception as e:
        logger.error(f"Error during Corn disease prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/info")
async def corn_disease_info():
    """
    Get information about the supported Corn diseases.
    """
    disease_info = {
        "Cercospora_leaf_spot": {
            "description": "Cercospora leaf spot causes small, round, tan lesions on leaves.",
            "symptoms": [
                "Small brown or tan spots with purple halos",
                "Leaf blight in severe cases"
            ],
        },
        "Common_rust": {
            "description": "Common rust causes reddish-brown pustules on both leaf surfaces.",
            "symptoms": [
                "Reddish-brown, oval pustules on leaves",
                "Premature leaf death in severe cases"
            ],
        },
        "Northern_Leaf_Blight": {
            "description": "Northern leaf blight causes large, cigar-shaped grayish lesions on corn leaves.",
            "symptoms": [
                "Large, gray-green, cigar-shaped lesions",
                "Reduced photosynthesis and yield"
            ],
        },
        "Healthy": {
            "description": "No disease symptoms detected. Healthy corn leaf.",
            "symptoms": []
        }
    }

    return {
        "name": "Corn Leaf Disease Detection",
        "description": "API for detecting diseases in corn leaves using image analysis",
        "supported_diseases": disease_info
    }

# Function to add these routes to the main FastAPI app
def setup_corn_api_routes(app):
    app.include_router(router)
