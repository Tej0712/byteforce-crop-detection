from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime

from ..services.harvest.optimizer import HarvestOptimizerService, MaturityStage
from ..services.weather.forecast import WeatherForecastService

routes = APIRouter(
    prefix="/api/harvest",
    tags=["harvest optimization"],
    responses={404: {"description": "Not found"}},
)

# Initialize services
harvest_optimizer = HarvestOptimizerService()
weather_service = WeatherForecastService()

# Models
class Location(BaseModel):
    latitude: float
    longitude: float

class MaturityAnalysisRequest(BaseModel):
    crop_type: str
    moisture_content: Optional[float] = None
    visual_indicators: Optional[List[str]] = None
    planting_date: Optional[str] = None
    flowering_date: Optional[str] = None

class HarvestReadinessRequest(BaseModel):
    crop_type: str
    maturity_stage: str
    moisture_content: Optional[float] = None
    location: Optional[Location] = None

@routes.post("/analyze-maturity")
async def analyze_crop_maturity(request: MaturityAnalysisRequest):
    """
    Analyze crop maturity and provide harvest recommendations
    """
    try:
        result = harvest_optimizer.analyze_maturity(
            crop_type=request.crop_type,
            moisture_content=request.moisture_content,
            visual_indicators=request.visual_indicators,
            planting_date=request.planting_date,
            flowering_date=request.flowering_date
        )
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing crop maturity: {str(e)}")

@routes.post("/evaluate-readiness")
async def evaluate_harvest_readiness(request: HarvestReadinessRequest):
    """
    Evaluate harvest readiness and identify optimal harvest days
    """
    try:
        # Convert maturity stage string to enum
        try:
            maturity_stage = MaturityStage(request.maturity_stage.lower())
        except ValueError:
            maturity_stage = MaturityStage.EARLY
            
        # Get weather forecast if location is provided
        weather_forecast = None
        if request.location:
            weather_forecast = await weather_service.get_forecast(
                lat=request.location.latitude,
                lon=request.location.longitude
            )
        
        # Create maturity data dictionary
        maturity_data = {
            "maturity_stage": maturity_stage,
            "moisture_content": request.moisture_content
        }
        
        # Evaluate harvest readiness
        result = harvest_optimizer.evaluate_harvest_readiness(
            crop_type=request.crop_type,
            maturity_data=maturity_data,
            weather_forecast=weather_forecast
        )
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error evaluating harvest readiness: {str(e)}")

@routes.get("/parameters/{crop_type}")
async def get_harvest_parameters(crop_type: str):
    """
    Get harvest parameters for a specific crop type
    """
    try:
        if crop_type not in harvest_optimizer.harvest_parameters:
            raise HTTPException(status_code=404, detail=f"Crop type '{crop_type}' not found")
            
        parameters = harvest_optimizer.harvest_parameters[crop_type]
        
        return {
            "crop_type": crop_type,
            "parameters": parameters
        }
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=f"Error retrieving harvest parameters: {str(e)}")

@routes.get("/supported-crops")
async def get_supported_crops():
    """
    Get list of crop types supported by the harvest optimizer
    """
    try:
        crops = list(harvest_optimizer.harvest_parameters.keys())
        
        return {
            "supported_crops": crops
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving supported crops: {str(e)}")

@routes.post("/image-analysis")
async def analyze_crop_image(crop_type: str):
    """
    Placeholder for future image analysis endpoint.
    This would analyze uploaded crop images to detect maturity indicators.
    Currently returns mock data.
    """
    if crop_type not in harvest_optimizer.harvest_parameters:
        raise HTTPException(status_code=404, detail=f"Crop type '{crop_type}' not found")
        
    # Mock image analysis results
    mock_results = {
        "Sorghum": {
            "estimated_maturity_stage": "optimal",
            "estimated_moisture_content": 19.5,
            "detected_indicators": [
                "Black layer formation detected",
                "Majority of leaves turning yellow to brown",
                "Seeds appear hard and fully developed"
            ],
            "confidence_score": 0.85
        },
        "Corn": {
            "estimated_maturity_stage": "early",
            "estimated_moisture_content": 28.2,
            "detected_indicators": [
                "Kernels showing early dent formation",
                "Husks beginning to dry",
                "Some green still present in stalk"
            ],
            "confidence_score": 0.78
        },
        "Soybeans": {
            "estimated_maturity_stage": "late",
            "estimated_moisture_content": 12.5,
            "detected_indicators": [
                "95% of pods have reached mature color",
                "Most leaves have dropped from plants",
                "Seeds rattle in pods when shaken"
            ],
            "confidence_score": 0.92
        },
        "Wheat": {
            "estimated_maturity_stage": "optimal",
            "estimated_moisture_content": 13.5,
            "detected_indicators": [
                "Kernels hard and difficult to dent",
                "Straw has turned completely yellow",
                "Grain heads have drooped downward"
            ],
            "confidence_score": 0.88
        }
    }
    
    # Return mock results for the requested crop type
    if crop_type in mock_results:
        result = mock_results[crop_type]
        result["crop_type"] = crop_type
        return result
    
    # If crop type not in mock data, return generic results
    return {
        "crop_type": crop_type,
        "estimated_maturity_stage": "early",
        "estimated_moisture_content": None,
        "detected_indicators": [
            "Unable to determine specific indicators for this crop type",
            "Consider manual assessment of maturity"
        ],
        "confidence_score": 0.5
    }