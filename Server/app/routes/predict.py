from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from typing import Optional
import os
import sys
import tempfile
import logging
from PIL import Image
import io
import numpy as np
import cv2
import random  # For testing only - to be replaced with actual image analysis

# Add the parent directory to the path
parent_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

# Import API client
sys.path.insert(0, os.path.join(parent_dir, "Model"))
from perenual_api import PerenualAPI

# Set up logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize API client
perenual_api = PerenualAPI()

# Common plant categories for basic image analysis
PLANT_CATEGORIES = [
    "Tree", "Shrub", "Flower", "Vegetable", "Fruit", "Herb", "Succulent", "Grass", "Vine"
]

# Common leaf shapes for basic identification
LEAF_SHAPES = [
    "Oval", "Round", "Linear", "Heart-shaped", "Triangular", "Lobed", "Compound", "Needle-like"
]

@router.post("/")
async def analyze_plant(
    file: UploadFile = File(...),
    plant_name: Optional[str] = Form(None)
):
    """
    Analyze a plant image and get information about it.
    If plant_name is provided, fetch detailed information.
    If not, perform image analysis to extract features.
    
    Parameters:
    - file: The image file to analyze
    - plant_name: Optional name of the plant if known
    
    Returns:
    - Plant information based on image analysis and/or name lookup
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
        
        # Load the image for analysis
        try:
            image = Image.open(temp_path)
            image_np = np.array(image)
            
            # Basic image analysis to extract plant features
            features = extract_image_features(image_np)
            
            # Get top matching plant categories based on features
            suggested_categories = get_suggested_plant_types(features)
            
            # If plant name is provided, use it to get detailed information
            if plant_name:
                # Get plant information from Perenual API
                plant_info = perenual_api.get_species_list(query=plant_name)
                
                # Get some generic treatment recommendations
                treatment = perenual_api.get_plant_recommendations("Common plant issues")
                
                result = {
                    "filename": file.filename,
                    "plant_name": plant_name,
                    "plant_info": plant_info.get("data", []) if "data" in plant_info else [],
                    "treatment": treatment,
                    "image_analysis": features,
                    "suggested_categories": suggested_categories
                }
            else:
                # Without plant name, return the image analysis results
                # Use the features to search for similar plants
                top_match = suggested_categories[0] if suggested_categories else "Unknown Plant"
                
                # Search for plants of this category
                plant_suggestions = perenual_api.get_species_list(query=top_match)
                
                result = {
                    "filename": file.filename,
                    "image_analysis": features,
                    "suggested_categories": suggested_categories,
                    "plant_suggestions": plant_suggestions.get("data", [])[:5] if "data" in plant_suggestions else [],
                    "message": "Based on image analysis, we've identified some possible plant matches. Select a match or provide a plant name for more detailed information."
                }
            
            # Clean up the temporary file
            os.unlink(temp_path)
            
            return result
        
        except Exception as e:
            logger.error(f"Error processing image: {e}")
            os.unlink(temp_path)  # Clean up on error
            raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")
    
    except Exception as e:
        logger.error(f"Error during analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def extract_image_features(image):
    """
    Extract basic visual features from the plant image.
    
    Args:
        image: Numpy array of the image
        
    Returns:
        dict: Dictionary of image features
    """
    try:
        # Convert to RGB if needed
        if len(image.shape) == 3 and image.shape[2] == 3:
            rgb_img = image
        else:
            # If grayscale or has alpha channel, convert to RGB
            rgb_img = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Get image dimensions
        height, width = rgb_img.shape[:2]
        
        # Extract color information
        mean_color = rgb_img.mean(axis=(0, 1))
        r, g, b = mean_color
        
        # Calculate greenness (higher value indicates more green, likely a plant)
        greenness = g / (r + g + b + 0.001)  # Add small value to avoid division by zero
        
        # Simplified leaf detection
        # Convert to HSV for better color segmentation
        hsv_img = cv2.cvtColor(rgb_img, cv2.COLOR_RGB2HSV)
        
        # Define green range in HSV
        lower_green = np.array([25, 40, 40])
        upper_green = np.array([85, 255, 255])
        
        # Create a mask for green areas (potential leaves)
        green_mask = cv2.inRange(hsv_img, lower_green, upper_green)
        
        # Calculate percentage of green (potential plant material)
        green_percentage = (np.sum(green_mask > 0) / (height * width)) * 100
        
        # Convert to grayscale for edge detection
        gray = cv2.cvtColor(rgb_img, cv2.COLOR_RGB2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Detect edges using Canny edge detector
        edges = cv2.Canny(blurred, 50, 150)
        
        # Calculate edge density (complexity of the plant structure)
        edge_percentage = (np.sum(edges > 0) / (height * width)) * 100
        
        # Pack features into dictionary
        features = {
            'green_percentage': float(green_percentage),
            'edge_percentage': float(edge_percentage),
            'greenness': float(greenness),
            'mean_red': float(r),
            'mean_green': float(g),
            'mean_blue': float(b),
            'image_height': height,
            'image_width': width,
            'leaf_shape': get_leaf_shape(edge_percentage, green_percentage)
        }
        
        return features
    
    except Exception as e:
        logger.error(f"Error extracting image features: {e}")
        # Return basic features if analysis fails
        return {
            'green_percentage': 0,
            'edge_percentage': 0,
            'greenness': 0,
            'analysis_error': str(e)
        }

def get_leaf_shape(edge_percentage, green_percentage):
    """
    Estimate leaf shape based on edge and green percentages.
    This is a simplified approximation - real leaf shape detection would be more complex.
    
    Args:
        edge_percentage: Percentage of edges in the image
        green_percentage: Percentage of green in the image
        
    Returns:
        str: Estimated leaf shape
    """
    # This is a simplified estimation - in a real system this would use more sophisticated image analysis
    if edge_percentage < 5 and green_percentage > 40:
        return "Round or Oval"
    elif edge_percentage > 15 and green_percentage > 30:
        return "Lobed or Compound"
    elif edge_percentage > 10 and green_percentage < 30:
        return "Needle-like or Linear"
    else:
        return "Undetermined"

def get_suggested_plant_types(features):
    """
    Based on image features, suggest possible plant types.
    
    Args:
        features: Dictionary of image features
        
    Returns:
        list: List of suggested plant types/categories
    """
    # In a real system, this would use machine learning or more sophisticated analysis
    # This is a simplified rule-based approach for demonstration
    
    suggestions = []
    
    # High greenness suggests a leafy plant
    if features.get('greenness', 0) > 0.4:
        if features.get('edge_percentage', 0) > 15:
            suggestions.append("Tree")
            suggestions.append("Shrub")
        else:
            suggestions.append("Grass")
            suggestions.append("Herb")
    
    # Medium greenness could be flowering plants or vegetables
    elif features.get('greenness', 0) > 0.3:
        if features.get('green_percentage', 0) > 30:
            suggestions.append("Vegetable")
            suggestions.append("Herb")
        else:
            suggestions.append("Flower")
            suggestions.append("Succulent")
    
    # Low greenness but still plant-like could be succulents, fruits, or dry plants
    elif features.get('greenness', 0) > 0.2:
        if features.get('edge_percentage', 0) < 10:
            suggestions.append("Succulent")
        else:
            suggestions.append("Fruit")
            suggestions.append("Vine")
    
    # If we couldn't determine, add some common categories
    if not suggestions:
        suggestions = ["Plant", "Flower", "Herb"]
    
    return suggestions[:3]  # Return top 3 suggestions