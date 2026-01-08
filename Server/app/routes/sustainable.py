from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

from ..services.sustainable.recommendations import SustainableFarmingService

router = APIRouter(
    prefix="/api/sustainable",
    tags=["sustainable farming"],
    responses={404: {"description": "Not found"}},
)

# Initialize services
sustainable_service = SustainableFarmingService()

# Models
class Location(BaseModel):
    latitude: float
    longitude: float

class RecommendationRequest(BaseModel):
    crop_type: Optional[str] = None
    soil_erosion_risk: Optional[str] = None
    disease_present: Optional[bool] = None
    field_location: Optional[Location] = None
    current_practices: Optional[List[str]] = None

@router.post("/recommendations")
async def get_sustainable_recommendations(request: RecommendationRequest):
    """
    Get sustainable farming practice recommendations
    """
    try:
        # Convert field location to dict if provided
        field_location = None
        if request.field_location:
            field_location = {
                "latitude": request.field_location.latitude,
                "longitude": request.field_location.longitude
            }
        
        # Get recommendations
        recommendations = sustainable_service.get_recommendations(
            crop_type=request.crop_type,
            soil_erosion_risk=request.soil_erosion_risk,
            disease_present=request.disease_present,
            field_location=field_location,
            current_practices=request.current_practices
        )
        
        return {
            "recommendations": recommendations
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {str(e)}")

@router.get("/practices")
async def get_all_sustainable_practices():
    """
    Get all available sustainable farming practices
    """
    try:
        practices = sustainable_service.get_all_practices()
        
        return {
            "practices": practices
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving practices: {str(e)}")