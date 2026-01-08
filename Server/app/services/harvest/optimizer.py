from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import numpy as np
from enum import Enum

class MaturityStage(str, Enum):
    """Enum for crop maturity stages"""
    IMMATURE = "immature"
    EARLY = "early"
    OPTIMAL = "optimal"
    LATE = "late"
    OVER_MATURE = "over_mature"

class HarvestOptimizerService:
    """
    Service for optimizing harvest timing based on crop maturity,
    weather forecasts, and other factors.
    """
    
    def __init__(self):
        # Load harvest parameters database
        self.harvest_parameters = self._load_harvest_parameters()
        
    def _load_harvest_parameters(self) -> Dict[str, Any]:
        """
        Load harvest parameters for different crops
        """
        return {
            "Sorghum": {
                "optimal_moisture": {
                    "min": 18.0,
                    "max": 20.0
                },
                "grain_color_indicators": [
                    "Medium brown indicates early maturity",
                    "Dark brown or black indicates optimal maturity",
                    "Black with some grain shattering indicates over-maturity"
                ],
                "visual_indicators": [
                    "Black layer formation at base of kernels indicates physiological maturity",
                    "Majority of leaves turning yellow to brown",
                    "Seeds are hard and difficult to dent with thumbnail"
                ],
                "harvesting_notes": [
                    "Harvest when grain moisture content is between 18-20% for optimal quality",
                    "Can be harvested at 25% moisture but will require artificial drying",
                    "Delaying harvest below 15% moisture can increase risk of shattering losses"
                ],
                "weather_considerations": [
                    "Avoid harvesting during wet conditions to prevent mold development",
                    "Hot, dry conditions can accelerate dry-down but increase risk of shattering",
                    "Heavy dews can temporarily increase grain moisture, aim for harvesting later in day"
                ],
                "days_to_harvest": {
                    "from_flowering": 30,
                    "total_growing_days": 90,
                    "typical_harvest_window_days": 14
                }
            },
            "Corn": {
                "optimal_moisture": {
                    "min": 23.0,
                    "max": 25.0
                },
                "grain_color_indicators": [
                    "Yellow with some denting indicates early maturity",
                    "Deep yellow with significant denting indicates optimal maturity",
                    "Dark yellow with full dent and black layer formation indicates full maturity"
                ],
                "visual_indicators": [
                    "Black layer formation at base of kernels indicates physiological maturity",
                    "Husks turning brown",
                    "Kernels are firm and show dent"
                ],
                "harvesting_notes": [
                    "Field corn should be harvested at 23-25% moisture for optimal quality",
                    "Can be harvested at higher moisture but will require artificial drying",
                    "Harvest below 18% moisture increases risk of kernel damage"
                ],
                "weather_considerations": [
                    "Avoid harvesting during wet conditions to prevent mold development",
                    "Frost can accelerate dry-down but may affect quality if crop not physiologically mature",
                    "Extended field drying increases risk of stalk lodging and ear drop"
                ],
                "days_to_harvest": {
                    "from_silking": 55,
                    "total_growing_days": 110,
                    "typical_harvest_window_days": 21
                }
            },
            "Soybeans": {
                "optimal_moisture": {
                    "min": 13.0,
                    "max": 15.0
                },
                "grain_color_indicators": [
                    "Green to yellow pods indicate early maturity",
                    "Brown pods with yellow-brown seeds indicate optimal maturity",
                    "Dark brown pods with signs of shattering indicate over-maturity"
                ],
                "visual_indicators": [
                    "95% of pods have reached mature color (tan)",
                    "Seeds rattle in pods when shaken",
                    "Leaves have dropped from plants"
                ],
                "harvesting_notes": [
                    "Harvest when seed moisture content is between 13-15% for optimal quality",
                    "Can be harvested at higher moisture but increased risk of seed damage during threshing",
                    "Harvest below 12% moisture increases risk of split beans and harvest loss"
                ],
                "weather_considerations": [
                    "Avoid harvesting when pods are wet from dew or rain to prevent seed staining",
                    "Alternating wet and dry conditions can cause pods to expand and contract, increasing shattering",
                    "Hot, dry conditions accelerate dry-down but increase risk of shattering losses"
                ],
                "days_to_harvest": {
                    "from_flowering": 80,
                    "total_growing_days": 120,
                    "typical_harvest_window_days": 10
                }
            },
            "Wheat": {
                "optimal_moisture": {
                    "min": 13.0,
                    "max": 14.0
                },
                "grain_color_indicators": [
                    "Green to yellow kernels indicate early maturity",
                    "Yellow to light gold kernels indicate optimal maturity",
                    "Dark gold to amber indicates over-maturity"
                ],
                "visual_indicators": [
                    "Kernels are hard and difficult to dent with thumbnail",
                    "Straw has turned completely yellow with no green",
                    "Grain heads have drooped downward"
                ],
                "harvesting_notes": [
                    "Harvest when grain moisture content is between 13-14% for optimal quality",
                    "Can be harvested at higher moisture but will require artificial drying",
                    "Delaying harvest below 12% moisture can increase risk of shattering losses"
                ],
                "weather_considerations": [
                    "Avoid harvesting during wet conditions to prevent sprouting in the head",
                    "Hot, dry conditions can accelerate dry-down but increase risk of shattering",
                    "Alternating wet and dry conditions can decrease test weight and quality"
                ],
                "days_to_harvest": {
                    "from_heading": 40,
                    "total_growing_days": 120,
                    "typical_harvest_window_days": 7
                }
            }
        }
        
    def analyze_maturity(
        self,
        crop_type: str,
        moisture_content: Optional[float] = None,
        visual_indicators: Optional[List[str]] = None,
        planting_date: Optional[str] = None,
        flowering_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze crop maturity and provide harvest recommendations
        
        Args:
            crop_type: Type of crop (e.g., Sorghum, Corn)
            moisture_content: Current moisture content of the grain
            visual_indicators: List of observed visual indicators
            planting_date: Date when the crop was planted
            flowering_date: Date when the crop began flowering
            
        Returns:
            Dictionary with maturity analysis and recommendations
        """
        if crop_type not in self.harvest_parameters:
            return {
                "error": f"Crop type '{crop_type}' not found in database",
                "supported_crops": list(self.harvest_parameters.keys())
            }
            
        crop_params = self.harvest_parameters[crop_type]
        
        # Determine maturity stage
        maturity_stage = self._determine_maturity_stage(
            crop_type=crop_type,
            moisture_content=moisture_content,
            visual_indicators=visual_indicators
        )
        
        # Calculate estimated days to harvest based on dates if provided
        days_to_harvest = None
        harvest_window = None
        
        if planting_date:
            plant_date = datetime.strptime(planting_date, "%Y-%m-%d")
            days_since_planting = (datetime.now() - plant_date).days
            
            total_days = crop_params["days_to_harvest"]["total_growing_days"]
            estimated_days_to_harvest = max(0, total_days - days_since_planting)
            
            if estimated_days_to_harvest > 0:
                harvest_window = {
                    "start": (plant_date + timedelta(days=total_days - crop_params["days_to_harvest"]["typical_harvest_window_days"])).strftime("%Y-%m-%d"),
                    "optimal": (plant_date + timedelta(days=total_days)).strftime("%Y-%m-%d"),
                    "end": (plant_date + timedelta(days=total_days + crop_params["days_to_harvest"]["typical_harvest_window_days"])).strftime("%Y-%m-%d")
                }
                
            days_to_harvest = estimated_days_to_harvest
            
        elif flowering_date and "from_flowering" in crop_params["days_to_harvest"]:
            flower_date = datetime.strptime(flowering_date, "%Y-%m-%d")
            days_since_flowering = (datetime.now() - flower_date).days
            
            days_from_flowering = crop_params["days_to_harvest"]["from_flowering"]
            estimated_days_to_harvest = max(0, days_from_flowering - days_since_flowering)
            
            if estimated_days_to_harvest > 0:
                harvest_window = {
                    "start": (flower_date + timedelta(days=days_from_flowering - 5)).strftime("%Y-%m-%d"),
                    "optimal": (flower_date + timedelta(days=days_from_flowering)).strftime("%Y-%m-%d"),
                    "end": (flower_date + timedelta(days=days_from_flowering + 5)).strftime("%Y-%m-%d")
                }
                
            days_to_harvest = estimated_days_to_harvest
        
        result = {
            "crop_type": crop_type,
            "maturity_stage": maturity_stage,
            "harvest_parameters": {
                "optimal_moisture": crop_params["optimal_moisture"],
                "current_moisture": moisture_content if moisture_content else None
            },
            "visual_indicators": crop_params["visual_indicators"],
            "harvesting_notes": crop_params["harvesting_notes"],
            "weather_considerations": crop_params["weather_considerations"],
            "recommendations": self._generate_recommendations(
                crop_type=crop_type, 
                maturity_stage=maturity_stage,
                moisture_content=moisture_content
            )
        }
        
        if days_to_harvest is not None:
            result["days_to_harvest"] = days_to_harvest
            
        if harvest_window:
            result["harvest_window"] = harvest_window
            
        return result
    
    def _determine_maturity_stage(
        self,
        crop_type: str,
        moisture_content: Optional[float] = None,
        visual_indicators: Optional[List[str]] = None
    ) -> MaturityStage:
        """
        Determine the maturity stage based on moisture content and visual indicators
        
        Args:
            crop_type: Type of crop
            moisture_content: Current moisture content of the grain
            visual_indicators: List of observed visual indicators
            
        Returns:
            MaturityStage enum value
        """
        crop_params = self.harvest_parameters[crop_type]
        
        # If moisture content is provided, use it as primary indicator
        if moisture_content is not None:
            optimal_min = crop_params["optimal_moisture"]["min"]
            optimal_max = crop_params["optimal_moisture"]["max"]
            
            if moisture_content > optimal_max + 10:
                return MaturityStage.IMMATURE
            elif moisture_content > optimal_max:
                return MaturityStage.EARLY
            elif optimal_min <= moisture_content <= optimal_max:
                return MaturityStage.OPTIMAL
            elif moisture_content < optimal_min and moisture_content > optimal_min - 5:
                return MaturityStage.LATE
            else:
                return MaturityStage.OVER_MATURE
        
        # If visual indicators are provided, use them as backup
        # This is a simplified approximation for demo purposes
        if visual_indicators and len(visual_indicators) > 0:
            # Count matches for specific keywords to estimate stage
            immature_keywords = ["green", "immature", "developing"]
            early_keywords = ["early", "beginning", "starting"]
            optimal_keywords = ["optimal", "ready", "mature", "black layer"]
            late_keywords = ["late", "drying", "dry"]
            over_keywords = ["over", "shatter", "loss", "falling"]
            
            # Count occurrences of keywords in the indicators
            counts = {
                MaturityStage.IMMATURE: sum(1 for ind in visual_indicators if any(k in ind.lower() for k in immature_keywords)),
                MaturityStage.EARLY: sum(1 for ind in visual_indicators if any(k in ind.lower() for k in early_keywords)),
                MaturityStage.OPTIMAL: sum(1 for ind in visual_indicators if any(k in ind.lower() for k in optimal_keywords)),
                MaturityStage.LATE: sum(1 for ind in visual_indicators if any(k in ind.lower() for k in late_keywords)),
                MaturityStage.OVER_MATURE: sum(1 for ind in visual_indicators if any(k in ind.lower() for k in over_keywords))
            }
            
            # Return the stage with the most keyword matches
            return max(counts.items(), key=lambda x: x[1])[0]
        
        # Default to early if insufficient data
        return MaturityStage.EARLY
    
    def _generate_recommendations(
        self,
        crop_type: str,
        maturity_stage: MaturityStage,
        moisture_content: Optional[float] = None
    ) -> List[str]:
        """
        Generate harvest recommendations based on maturity stage
        
        Args:
            crop_type: Type of crop
            maturity_stage: Current maturity stage
            moisture_content: Current moisture content
            
        Returns:
            List of recommendation strings
        """
        crop_params = self.harvest_parameters[crop_type]
        recommendations = []
        
        if maturity_stage == MaturityStage.IMMATURE:
            recommendations.append("Crop is not ready for harvest. Harvesting now would result in poor quality and high drying costs.")
            recommendations.append("Continue monitoring for maturity indicators.")
            if moisture_content:
                opt_min = crop_params["optimal_moisture"]["min"]
                recommendations.append(f"Current moisture content is too high (optimal is {opt_min}%–{crop_params['optimal_moisture']['max']}%).")
                
        elif maturity_stage == MaturityStage.EARLY:
            recommendations.append("Crop is approaching harvest readiness but is still early.")
            recommendations.append("Begin preparing harvest equipment.")
            recommendations.append("Monitor closely for optimal harvest timing.")
            
        elif maturity_stage == MaturityStage.OPTIMAL:
            recommendations.append("Crop is at optimal harvest stage.")
            recommendations.append("Prioritize harvesting as soon as weather conditions permit.")
            recommendations.append("Monitor weather forecasts for optimal harvest window.")
            
        elif maturity_stage == MaturityStage.LATE:
            recommendations.append("Crop is past optimal harvest stage but still harvestable.")
            recommendations.append("Harvest as soon as possible to minimize quality loss.")
            recommendations.append("Be aware of increased risk of harvest losses due to shattering or lodging.")
            
        elif maturity_stage == MaturityStage.OVER_MATURE:
            recommendations.append("Crop is over-mature with increased risk of yield loss.")
            recommendations.append("Harvest immediately to minimize further losses.")
            recommendations.append("Consider adjusting equipment to minimize harvest losses from shattering.")
            
        # Add moisture-specific recommendations if available
        if moisture_content:
            opt_min = crop_params["optimal_moisture"]["min"]
            opt_max = crop_params["optimal_moisture"]["max"]
            
            if moisture_content > opt_max:
                recommendations.append(f"Current moisture content ({moisture_content:.1f}%) is above optimal range ({opt_min}%–{opt_max}%). Additional drying will be required.")
            elif opt_min <= moisture_content <= opt_max:
                recommendations.append(f"Current moisture content ({moisture_content:.1f}%) is within optimal range ({opt_min}%–{opt_max}%).")
            else:
                recommendations.append(f"Current moisture content ({moisture_content:.1f}%) is below optimal range ({opt_min}%–{opt_max}%). Be aware of increased shattering risk.")
        
        # Add weather considerations
        recommendations.append("Weather considerations:")
        for consideration in crop_params["weather_considerations"]:
            recommendations.append(f"• {consideration}")
        
        return recommendations
    
    def evaluate_harvest_readiness(
        self,
        crop_type: str,
        maturity_data: Dict[str, Any],
        weather_forecast: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Evaluate harvest readiness and identify optimal harvest days based on 
        crop maturity and weather forecast
        
        Args:
            crop_type: Type of crop
            maturity_data: Dictionary with maturity assessment data
            weather_forecast: Weather forecast for upcoming days
            
        Returns:
            Dictionary with harvest readiness evaluation
        """
        if crop_type not in self.harvest_parameters:
            return {
                "error": f"Crop type '{crop_type}' not found in database",
                "supported_crops": list(self.harvest_parameters.keys())
            }
        
        # Get maturity stage and moisture content
        maturity_stage = maturity_data.get("maturity_stage", MaturityStage.EARLY)
        moisture_content = maturity_data.get("moisture_content")
        
        # Base readiness score on maturity stage (0-100)
        base_readiness = {
            MaturityStage.IMMATURE: 0,
            MaturityStage.EARLY: 40,
            MaturityStage.OPTIMAL: 90,
            MaturityStage.LATE: 70,
            MaturityStage.OVER_MATURE: 50
        }[maturity_stage]
        
        # Adjust for moisture if available
        moisture_adjustment = 0
        if moisture_content:
            crop_params = self.harvest_parameters[crop_type]
            opt_min = crop_params["optimal_moisture"]["min"]
            opt_max = crop_params["optimal_moisture"]["max"]
            
            if opt_min <= moisture_content <= opt_max:
                moisture_adjustment = 10
            elif moisture_content > opt_max:
                # The further from optimal, the larger the penalty
                moisture_adjustment = -min(40, int((moisture_content - opt_max) * 4))
            else:
                # Below optimal gets a smaller penalty
                moisture_adjustment = -min(20, int((opt_min - moisture_content) * 4))
        
        # Calculate overall readiness score
        readiness_score = min(100, max(0, base_readiness + moisture_adjustment))
        
        result = {
            "crop_type": crop_type,
            "readiness_score": readiness_score,
            "readiness_level": self._get_readiness_level(readiness_score),
            "maturity_stage": maturity_stage,
        }
        
        # Add forecast-based recommendations if weather data is provided
        if weather_forecast:
            harvest_days = self._identify_optimal_harvest_days(
                crop_type, maturity_stage, weather_forecast
            )
            
            result["optimal_harvest_days"] = harvest_days
            
            # Add recommendations based on forecast
            result["weather_based_recommendations"] = self._generate_weather_recommendations(
                crop_type, maturity_stage, weather_forecast
            )
        
        return result
    
    def _get_readiness_level(self, score: int) -> str:
        """Convert numeric score to descriptive readiness level"""
        if score < 20:
            return "Not Ready"
        elif score < 50:
            return "Approaching Readiness"
        elif score < 75:
            return "Ready"
        elif score < 90:
            return "Optimal"
        else:
            return "Highly Optimal"
    
    def _identify_optimal_harvest_days(
        self,
        crop_type: str,
        maturity_stage: MaturityStage,
        weather_forecast: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Identify optimal days for harvesting based on weather forecast
        
        Args:
            crop_type: Type of crop
            maturity_stage: Current maturity stage
            weather_forecast: Weather forecast for upcoming days
            
        Returns:
            List of optimal harvest days with scores
        """
        crop_params = self.harvest_parameters[crop_type]
        harvest_days = []
        
        # Skip evaluation if crop is immature
        if maturity_stage == MaturityStage.IMMATURE:
            return []
            
        # Weight factors for different weather attributes
        weights = {
            "precipitation_chance": -0.5,  # Higher chance = worse for harvest
            "humidity": -0.3,              # Higher humidity = worse for harvest
            "wind_speed": -0.2,            # Higher wind can be problematic
            "temperature_max": 0.2         # Higher temperature can be good for drying
        }
        
        # Process each forecast day
        for day_index, day in enumerate(weather_forecast):
            # Skip processing if missing key data
            if not all(k in day for k in ["date", "precipitation_chance", "humidity"]):
                continue
                
            # Base score depends on maturity stage
            if maturity_stage == MaturityStage.OPTIMAL:
                base_score = 80
            elif maturity_stage == MaturityStage.LATE or maturity_stage == MaturityStage.EARLY:
                base_score = 60
            elif maturity_stage == MaturityStage.OVER_MATURE:
                base_score = 90  # Urgent to harvest
            else:
                base_score = 30
                
            # Adjust score based on weather conditions
            weather_score = 0
            
            # Precipitation is a major factor
            precip_chance = day.get("precipitation_chance", 0)
            if precip_chance > 60:
                weather_score -= 50  # Heavy rain makes harvest very difficult
            elif precip_chance > 30:
                weather_score -= 30  # Moderate rain is problematic
            elif precip_chance <= 10:
                weather_score += 20  # Clear day is good
                
            # Humidity affects grain moisture
            humidity = day.get("humidity", 50)
            if humidity > 80:
                weather_score -= 20
            elif humidity < 40:
                weather_score += 10
                
            # Wind speed considerations
            wind_speed = day.get("wind_speed", 5)
            if wind_speed > 25:
                weather_score -= 30  # Very windy conditions are bad
            elif wind_speed > 15:
                weather_score -= 15  # Moderately windy is concerning
            elif 5 <= wind_speed <= 15:
                weather_score += 5   # Light wind can help dry
                
            # Temperature considerations
            if "temperature" in day and "max" in day["temperature"]:
                temp_max = day["temperature"]["max"]
                if temp_max > 30:  # Hot day
                    weather_score += 10
                elif temp_max < 10:  # Cold day
                    weather_score -= 10
                    
            # Calculate final score
            final_score = min(100, max(0, base_score + weather_score))
            
            # Determine if this is a good harvest day
            is_optimal = final_score >= 70
            is_acceptable = final_score >= 50
            is_poor = final_score < 50
            
            harvest_days.append({
                "date": day["date"],
                "score": final_score,
                "is_optimal": is_optimal,
                "is_acceptable": is_acceptable,
                "is_poor": is_poor,
                "weather_summary": day.get("weather_description", ""),
                "precip_chance": precip_chance,
                "recommendations": self._get_day_specific_recommendations(
                    crop_type, final_score, day
                )
            })
            
        return harvest_days
    
    def _get_day_specific_recommendations(
        self,
        crop_type: str,
        score: float,
        forecast: Dict[str, Any]
    ) -> List[str]:
        """Generate day-specific harvest recommendations"""
        recommendations = []
        
        if score >= 80:
            recommendations.append("Excellent harvesting conditions. Prioritize harvesting on this day.")
        elif score >= 60:
            recommendations.append("Good harvesting conditions. Suitable for harvest operations.")
        elif score >= 40:
            recommendations.append("Marginal conditions. Harvest if necessary but be prepared for potential challenges.")
        else:
            recommendations.append("Poor harvesting conditions. Consider delaying harvest if possible.")
            
        # Precipitation-specific advice
        precip_chance = forecast.get("precipitation_chance", 0)
        if precip_chance > 60:
            recommendations.append("High precipitation risk. Not recommended for harvest.")
        elif precip_chance > 30:
            recommendations.append("Moderate precipitation risk. Monitor weather closely.")
            
        # Humidity-specific advice
        humidity = forecast.get("humidity", 50)
        if humidity > 80:
            recommendations.append("High humidity may increase grain moisture. Consider harvesting later in the day.")
        elif humidity < 40 and crop_type in ["Soybeans", "Wheat"]:
            recommendations.append("Low humidity increases shattering risk. Consider harvesting in early morning.")
            
        # Wind-specific advice
        wind_speed = forecast.get("wind_speed", 5)
        if wind_speed > 20:
            recommendations.append(f"High wind speeds ({wind_speed} km/h) may cause harvest losses. Use caution.")
        
        return recommendations
    
    def _generate_weather_recommendations(
        self,
        crop_type: str,
        maturity_stage: MaturityStage,
        weather_forecast: List[Dict[str, Any]]
    ) -> List[str]:
        """Generate overall recommendations based on weather forecast"""
        recommendations = []
        
        # Skip detailed recommendations for immature crops
        if maturity_stage == MaturityStage.IMMATURE:
            recommendations.append("Crop is not mature enough for harvest. Continue monitoring.")
            return recommendations
            
        # Check for extended wet periods
        wet_days_count = sum(1 for day in weather_forecast if day.get("precipitation_chance", 0) > 50)
        wet_period = wet_days_count > len(weather_forecast) / 2
        
        # Check for optimal harvest windows
        good_days = [d for d in weather_forecast if d.get("precipitation_chance", 0) < 30 and d.get("humidity", 100) < 70]
        
        if maturity_stage in [MaturityStage.OPTIMAL, MaturityStage.LATE, MaturityStage.OVER_MATURE]:
            if wet_period and maturity_stage == MaturityStage.OVER_MATURE:
                recommendations.append("Urgent: Over-mature crop with extended wet period forecasted. Harvest at first opportunity to minimize losses.")
            elif wet_period and maturity_stage == MaturityStage.OPTIMAL:
                recommendations.append("Extended wet period forecasted. Consider harvesting at first available dry window.")
            elif len(good_days) > 0:
                good_dates = ", ".join([day["date"] for day in good_days[:3]])
                recommendations.append(f"Good harvest conditions forecasted on: {good_dates}")
            else:
                recommendations.append("Challenging weather conditions throughout forecast period. Consider prioritizing harvest when precipitation chance is lowest.")
        else:  # EARLY stage
            if len(good_days) > 0:
                recommendations.append("Monitor crop development. Favorable weather for harvest is approaching.")
            else:
                recommendations.append("Current weather conditions are not ideal for harvest. Continue monitoring crop development.")
        
        # Add crop-specific recommendations
        if crop_type == "Wheat" and any(day.get("precipitation_chance", 0) > 60 for day in weather_forecast[:3]):
            recommendations.append("Warning: Heavy precipitation forecasted may cause sprouting in mature wheat. Consider prioritizing harvest if crop is ready.")
        elif crop_type == "Soybeans" and any(day.get("humidity", 0) < 30 for day in weather_forecast[:3]):
            recommendations.append("Low humidity forecasted may increase shattering in soybeans. Consider harvesting during early morning when humidity is higher.")
            
        return recommendations