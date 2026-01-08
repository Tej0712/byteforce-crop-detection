import json
import os
import httpx
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

class WeatherForecastService:
    """
    Service for retrieving weather forecasts for agricultural planning
    """
    
    def __init__(self, api_key: Optional[str] = None):
        # Get API key from environment or constructor
        self.api_key = api_key or os.environ.get("WEATHER_API_KEY")
        self.base_url = "https://api.openweathermap.org/data/2.5"
        
    async def get_forecast(self, lat: float, lon: float, days: int = 7) -> List[Dict[str, Any]]:
        """
        Get weather forecast for a location
        
        Args:
            lat: Latitude
            lon: Longitude
            days: Number of days to forecast (max 7 for free tier)
            
        Returns:
            List of daily weather forecasts
        """
        if not self.api_key:
            # Return mock data if no API key is provided
            return self._get_mock_forecast(days)
            
        try:
            # Make API request
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/onecall",
                    params={
                        "lat": lat,
                        "lon": lon,
                        "exclude": "current,minutely,hourly,alerts",
                        "units": "metric",
                        "appid": self.api_key
                    }
                )
                
                if response.status_code != 200:
                    # Fall back to mock data if API call fails
                    return self._get_mock_forecast(days)
                    
                data = response.json()
                
                # Process the response to extract daily forecasts
                forecasts = []
                for day_data in data.get("daily", [])[:days]:
                    forecast = {
                        "date": datetime.fromtimestamp(day_data["dt"]).strftime("%Y-%m-%d"),
                        "temperature": {
                            "min": day_data["temp"]["min"],
                            "max": day_data["temp"]["max"]
                        },
                        "humidity": day_data["humidity"],
                        "wind_speed": day_data["wind_speed"],
                        "precipitation_chance": day_data["pop"] * 100,  # Convert to percentage
                        "weather_description": day_data["weather"][0]["description"],
                        "weather_icon": day_data["weather"][0]["icon"]
                    }
                    forecasts.append(forecast)
                    
                return forecasts
                
        except Exception as e:
            print(f"Error fetching weather: {str(e)}")
            return self._get_mock_forecast(days)
            
    def _get_mock_forecast(self, days: int = 7) -> List[Dict[str, Any]]:
        """
        Generate mock weather forecast data for testing
        
        Args:
            days: Number of days to forecast
            
        Returns:
            List of mock daily weather forecasts
        """
        forecasts = []
        start_date = datetime.now()
        
        # Weather patterns to cycle through
        patterns = [
            {"description": "Clear sky", "icon": "01d", "temp_min": 22, "temp_max": 28, "humidity": 40, "wind": 5, "precipitation": 0},
            {"description": "Few clouds", "icon": "02d", "temp_min": 20, "temp_max": 26, "humidity": 45, "wind": 8, "precipitation": 10},
            {"description": "Scattered clouds", "icon": "03d", "temp_min": 18, "temp_max": 24, "humidity": 50, "wind": 10, "precipitation": 20},
            {"description": "Broken clouds", "icon": "04d", "temp_min": 17, "temp_max": 23, "humidity": 55, "wind": 12, "precipitation": 30},
            {"description": "Light rain", "icon": "10d", "temp_min": 16, "temp_max": 21, "humidity": 70, "wind": 15, "precipitation": 60},
            {"description": "Moderate rain", "icon": "09d", "temp_min": 15, "temp_max": 20, "humidity": 80, "wind": 18, "precipitation": 80},
            {"description": "Clear sky", "icon": "01d", "temp_min": 23, "temp_max": 29, "humidity": 35, "wind": 7, "precipitation": 0}
        ]
        
        for i in range(days):
            day = start_date + timedelta(days=i)
            pattern = patterns[i % len(patterns)]
            
            forecast = {
                "date": day.strftime("%Y-%m-%d"),
                "temperature": {
                    "min": pattern["temp_min"],
                    "max": pattern["temp_max"]
                },
                "humidity": pattern["humidity"],
                "wind_speed": pattern["wind"],
                "precipitation_chance": pattern["precipitation"],
                "weather_description": pattern["description"],
                "weather_icon": pattern["icon"]
            }
            
            forecasts.append(forecast)
            
        return forecasts