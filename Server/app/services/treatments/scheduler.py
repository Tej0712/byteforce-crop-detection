from datetime import datetime, timedelta
import json
from typing import List, Dict, Any, Optional

class TreatmentScheduler:
    """
    Service for generating treatment schedules based on disease detection
    """
    
    def __init__(self):
        # Load disease treatment database (in production, this could be from a database)
        self.treatment_database = self._load_treatment_database()
        
    def _load_treatment_database(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Load the treatment database from a JSON file or database
        In this example, we'll use hardcoded data for demonstration
        """
        # In a real app, you would load this from a database or file
        return {
            "Leaf Rust": [
                {
                    "name": "Fungicide Application",
                    "application_method": "Foliar spray",
                    "frequency": "Once",
                    "duration_days": 1,
                    "repeat_days": 0,
                    "weather_constraints": ["avoid_rain", "avoid_high_wind"],
                    "notes": "Apply in early morning or late evening"
                },
                {
                    "name": "Field Monitoring",
                    "application_method": "Visual inspection",
                    "frequency": "Weekly",
                    "duration_days": 1,
                    "repeat_days": 7,
                    "repeat_count": 4,
                    "notes": "Check for disease spread"
                }
            ],
            "Anthracnose": [
                {
                    "name": "Fungicide Treatment",
                    "application_method": "Foliar spray",
                    "frequency": "Twice",
                    "duration_days": 1,
                    "repeat_days": 14,
                    "repeat_count": 2,
                    "weather_constraints": ["avoid_rain"],
                    "notes": "Use systemic fungicide"
                }
            ],
            "Downy Mildew": [
                {
                    "name": "Preventive Fungicide",
                    "application_method": "Soil drench",
                    "frequency": "Once",
                    "duration_days": 1,
                    "notes": "Apply before symptoms appear"
                },
                {
                    "name": "Improve Air Circulation",
                    "application_method": "Plant spacing",
                    "frequency": "Once",
                    "duration_days": 1,
                    "notes": "Thin plants if necessary"
                }
            ]
        }
    
    def generate_schedule(
        self, 
        disease_name: str,
        detection_date: Optional[datetime] = None,
        crop_type: Optional[str] = None,
        weather_forecast: Optional[List[Dict[str, Any]]] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate a treatment schedule based on disease, detection date, and other factors
        
        Args:
            disease_name: The detected disease name
            detection_date: Date when disease was detected (defaults to current date)
            crop_type: Type of crop (for crop-specific adjustments)
            weather_forecast: List of weather forecast data for scheduling adjustments
            
        Returns:
            List of scheduled treatments with dates
        """
        if detection_date is None:
            detection_date = datetime.now()
            
        # Get treatments for the disease
        treatments = self.treatment_database.get(disease_name, [])
        if not treatments:
            return []
            
        schedule = []
        start_date = detection_date
        
        for treatment in treatments:
            # Create base treatment schedule
            treatment_schedule = {
                "disease": disease_name,
                "name": treatment["name"],
                "application": treatment["application_method"],
                "notes": treatment.get("notes", "")
            }
            
            # Calculate start date (add 1 day buffer for preparation)
            treatment_start = start_date + timedelta(days=1)
            
            # Adjust for weather if forecast is available
            if weather_forecast and "weather_constraints" in treatment:
                treatment_start = self._adjust_for_weather(
                    treatment_start, 
                    treatment["weather_constraints"],
                    weather_forecast
                )
            
            # Calculate end date based on duration
            treatment_end = treatment_start + timedelta(days=treatment.get("duration_days", 1) - 1)
            
            # Format dates as strings
            treatment_schedule["start_date"] = treatment_start.strftime("%Y-%m-%d")
            treatment_schedule["end_date"] = treatment_end.strftime("%Y-%m-%d")
            
            # Set frequency
            treatment_schedule["frequency"] = treatment.get("frequency", "Once")
            
            # Add to schedule
            schedule.append(treatment_schedule)
            
            # Add repeated applications if needed
            if "repeat_days" in treatment and "repeat_count" in treatment:
                for i in range(treatment["repeat_count"] - 1):  # -1 because we already added the first one
                    repeat_start = treatment_start + timedelta(days=(i + 1) * treatment["repeat_days"])
                    repeat_end = repeat_start + timedelta(days=treatment.get("duration_days", 1) - 1)
                    
                    # Create a new dictionary for the repeated treatment
                    repeated_treatment = treatment_schedule.copy()
                    repeated_treatment["start_date"] = repeat_start.strftime("%Y-%m-%d")
                    repeated_treatment["end_date"] = repeat_end.strftime("%Y-%m-%d")
                    repeated_treatment["notes"] = f"Follow-up {i+1} - " + repeated_treatment["notes"]
                    
                    # Adjust for weather if forecast is available
                    if weather_forecast and "weather_constraints" in treatment:
                        # We can only adjust if the forecast extends this far
                        days_ahead = (repeat_start - detection_date).days
                        if days_ahead < len(weather_forecast):
                            new_start = self._adjust_for_weather(
                                repeat_start,
                                treatment["weather_constraints"],
                                weather_forecast[days_ahead:]
                            )
                            # If adjustment changed the date, update it
                            if new_start != repeat_start:
                                repeated_treatment["start_date"] = new_start.strftime("%Y-%m-%d")
                                repeated_treatment["end_date"] = (new_start + timedelta(days=treatment.get("duration_days", 1) - 1)).strftime("%Y-%m-%d")
                    
                    schedule.append(repeated_treatment)
        
        return schedule
    
    def _adjust_for_weather(
        self, 
        proposed_date: datetime, 
        constraints: List[str],
        forecast: List[Dict[str, Any]]
    ) -> datetime:
        """
        Adjust treatment date based on weather constraints and forecast
        
        Args:
            proposed_date: Originally proposed treatment date
            constraints: List of weather constraints for the treatment
            forecast: Weather forecast data
            
        Returns:
            Adjusted date that avoids problematic weather conditions
        """
        # Simplified weather adjustment logic
        # In a real app, this would be more sophisticated
        
        max_days_to_check = min(len(forecast), 7)  # Look up to 7 days ahead
        
        for day_offset in range(max_days_to_check):
            check_date = proposed_date + timedelta(days=day_offset)
            day_index = (check_date - proposed_date).days
            
            if day_index >= len(forecast):
                # Forecast doesn't extend this far
                break
                
            day_forecast = forecast[day_index]
            
            # Check if this day violates any constraints
            has_constraint_violation = False
            
            # Check rain constraint
            if "avoid_rain" in constraints and day_forecast.get("precipitation_chance", 0) > 30:
                has_constraint_violation = True
                
            # Check wind constraint
            if "avoid_high_wind" in constraints and day_forecast.get("wind_speed", 0) > 15:
                has_constraint_violation = True
                
            # If no violations, this day is good
            if not has_constraint_violation:
                return proposed_date + timedelta(days=day_offset)
        
        # If we couldn't find a good day, just return the original
        return proposed_date
    
    def get_notifications(self, schedule: List[Dict[str, Any]], days_ahead: int = 7) -> List[Dict[str, Any]]:
        """
        Generate notifications for upcoming treatments
        
        Args:
            schedule: Treatment schedule
            days_ahead: Number of days to look ahead for notifications
            
        Returns:
            List of notification objects
        """
        notifications = []
        today = datetime.now().date()
        
        for treatment in schedule:
            start_date = datetime.strptime(treatment["start_date"], "%Y-%m-%d").date()
            days_until = (start_date - today).days
            
            # Create notifications for treatments within the days_ahead window
            if 0 <= days_until <= days_ahead:
                notification = {
                    "title": f"Upcoming Treatment: {treatment['name']}",
                    "message": f"Treatment for {treatment['disease']} scheduled on {treatment['start_date']}. Application method: {treatment['application']}",
                    "days_until": days_until,
                    "treatment_id": id(treatment)  # Use a unique identifier for each treatment
                }
                notifications.append(notification)
        
        return notifications