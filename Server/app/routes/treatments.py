from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime

from ..services.treatments.scheduler import TreatmentScheduler
from ..services.weather.forecast import WeatherForecastService

router = APIRouter(
    prefix="/api/treatments",
    tags=["treatments"],
    responses={404: {"description": "Not found"}},
)

# Initialize services
treatment_scheduler = TreatmentScheduler()
weather_service = WeatherForecastService()

# Models
class Location(BaseModel):
    latitude: float
    longitude: float

class TreatmentScheduleRequest(BaseModel):
    disease_name: str
    detection_date: Optional[str] = None
    crop_type: Optional[str] = None
    location: Optional[Location] = None

class NotificationRequest(BaseModel):
    schedule: List[Dict[str, Any]]
    days_ahead: Optional[int] = 7

@router.post("/schedule")
async def generate_treatment_schedule(request: TreatmentScheduleRequest):
    """
    Generate a treatment schedule based on disease detection
    """
    try:
        # Parse detection date if provided
        detection_date = None
        if request.detection_date:
            detection_date = datetime.strptime(request.detection_date, "%Y-%m-%d")
        
        # Get weather forecast if location is provided
        weather_forecast = None
        if request.location:
            weather_forecast = await weather_service.get_forecast(
                lat=request.location.latitude,
                lon=request.location.longitude
            )
        
        # Generate treatment schedule
        schedule = treatment_scheduler.generate_schedule(
            disease_name=request.disease_name,
            detection_date=detection_date,
            crop_type=request.crop_type,
            weather_forecast=weather_forecast
        )
        
        # Generate notifications for the schedule
        notifications = treatment_scheduler.get_notifications(schedule)
        
        return {
            "schedule": schedule,
            "notifications": notifications,
            "weather_forecast": weather_forecast
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating treatment schedule: {str(e)}")

@router.post("/notifications")
async def get_treatment_notifications(request: NotificationRequest):
    """
    Get notifications for upcoming treatments in a schedule
    """
    try:
        notifications = treatment_scheduler.get_notifications(
            schedule=request.schedule,
            days_ahead=request.days_ahead
        )
        
        return {
            "notifications": notifications
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating notifications: {str(e)}")

@router.get("/diseases")
async def get_supported_diseases():
    """
    Get list of diseases that have treatment schedules
    """
    try:
        # Access the treatment database from the scheduler
        diseases = list(treatment_scheduler.treatment_database.keys())
        
        return {
            "diseases": diseases
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving disease list: {str(e)}")