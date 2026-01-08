import os
import tempfile
from fastapi import APIRouter, Body, HTTPException, File, UploadFile, Form
import logging
import base64

# Import the tomato disease predictor
from .tomato_disease import predict_tomato_disease

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router for API endpoints
router = APIRouter(prefix="/api/tomato", tags=["Tomato Disease API"])

@router.post("/predict")
async def predict_tomato_disease_endpoint(
    file: UploadFile = File(...),
    top_k: int = Form(3)
):
    """
    Predict Tomato leaf disease from an uploaded image.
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
        result = predict_tomato_disease(image_path=temp_path, top_k=top_k)
        
        # Clean up the temporary file
        os.unlink(temp_path)
        
        # Add filename to result if not an error
        if "error" not in result:
            result["filename"] = file.filename
        
        # Check if there's an error field in the result
        if "error" in result:
            # Return a 400 error with the error message
            raise HTTPException(status_code=400, detail=result["error"])
            
        return result
    
    except HTTPException as e:
        # Re-raise HTTP exceptions
        raise e
    except Exception as e:
        logger.error(f"Error during Tomato disease prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/predict-base64")
async def predict_tomato_disease_base64(data: dict = Body(...)):
    """
    Predict Tomato leaf disease from a base64-encoded image.
    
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
        result = predict_tomato_disease(image_path=temp_path, top_k=top_k)
        
        # Clean up the temporary file
        os.unlink(temp_path)
        
        return result
    
    except Exception as e:
        logger.error(f"Error during Tomato disease prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/info")
async def tomato_disease_info():
    """
    Get information about the supported Tomato diseases.
    
    Returns:
    - Information about the supported diseases and their treatments
    """
    disease_info = {
        "Tomato_Bacterial_spot": {
            "description": "Bacterial spot is a common disease caused by Xanthomonas bacteria that affects tomato plants, especially in warm, humid regions.",
            "symptoms": [
                "Small, water-soaked spots on leaves that enlarge to 1/4 inch",
                "Dark brown to black lesions with a yellow halo",
                "Spots on fruits begin as small, dark, raised spots",
                "Severely infected leaves turn yellow and drop"
            ],
            "treatment": "Apply copper-based bactericides every 7-10 days when symptoms first appear. Remove and destroy infected plants to prevent spread."
        },
        "Tomato_Early_blight": {
            "description": "Early blight is a fungal disease caused by Alternaria solani that affects tomato plants, starting with older leaves and progressing upward.",
            "symptoms": [
                "Dark brown spots with concentric rings (target-like appearance)",
                "Yellowing of leaf tissue surrounding the spots",
                "Spots often appear on older, lower leaves first",
                "Severely infected leaves dry up and drop"
            ],
            "treatment": "Apply fungicides containing chlorothalonil, mancozeb, or copper at first sign of disease. Remove lower infected leaves carefully."
        },
        "Tomato_Late_blight": {
            "description": "Late blight is a devastating fungal disease caused by Phytophthora infestans that can rapidly destroy tomato plants, especially in cool, wet conditions.",
            "symptoms": [
                "Pale green to brownish-black lesions on leaves, often with white fungal growth",
                "Dark brown to black lesions on stems",
                "Firm, dark, greasy-looking lesions on fruits",
                "Rapid wilting and collapse of foliage in humid conditions"
            ],
            "treatment": "Apply fungicides containing chlorothalonil, mancozeb, or copper hydroxide immediately when symptoms are detected. In severe cases, remove and destroy entire plants."
        },
        "Tomato_Leaf_Mold": {
            "description": "Leaf mold is a fungal disease caused by Passalora fulva (formerly Fulvia fulva) that primarily affects tomatoes grown in high humidity environments, especially in greenhouses.",
            "symptoms": [
                "Pale green or yellow spots on the upper leaf surface",
                "Olive-green to grayish-brown velvety mold on the undersides of leaves",
                "Leaves curl, wither and may drop",
                "Rarely affects stems, blossoms, or fruits"
            ],
            "treatment": "Apply fungicides containing chlorothalonil, mancozeb, or copper compounds when symptoms first appear. Improve greenhouse ventilation if growing indoors."
        }
    }
    
    return {
        "name": "Tomato Leaf Disease Detection",
        "description": "API for detecting diseases in tomato leaves using image analysis",
        "supported_diseases": disease_info
    }

# Function to add these routes to the main FastAPI app
def setup_tomato_api_routes(app):
    app.include_router(router)