from typing import List, Dict, Any, Optional

class SustainableFarmingService:
    """
    Service for recommending sustainable farming practices based on crop type,
    soil conditions, disease presence, and other factors.
    """
    
    def __init__(self):
        # Load sustainable practices database
        self.practices_database = self._load_practices_database()
        
    def _load_practices_database(self) -> Dict[str, Any]:
        """
        Load the sustainable practices database
        In a real app, this would come from a database
        """
        return {
            "cover_crops": {
                "name": "Cover Crops",
                "description": "Plants grown to cover the soil rather than for harvest",
                "benefits": [
                    "Reduces soil erosion",
                    "Improves soil health",
                    "Suppresses weeds",
                    "Increases biodiversity",
                    "Reduces need for fertilizers"
                ],
                "crop_compatibility": {
                    "Sorghum": ["Clover", "Vetch", "Winter Rye"],
                    "Corn": ["Clover", "Vetch", "Winter Rye", "Radish"],
                    "Soybeans": ["Cereal Rye", "Crimson Clover", "Oats"],
                    "Wheat": ["Clover", "Vetch", "Radish"],
                    "default": ["Clover", "Vetch"]
                },
                "implementation": "Plant cover crops immediately after harvest or interseed during late growing season.",
                "timeframe": "Plant 4-8 weeks before first frost for winter cover crops.",
                "cost_estimate": "Low to Medium (Seed costs: $20-50 per acre)",
                "resources": [
                    "USDA Cover Crop Chart",
                    "Sustainable Agriculture Research & Education (SARE) Cover Crop Guide"
                ]
            },
            "crop_rotation": {
                "name": "Crop Rotation",
                "description": "Practice of growing different crops in the same area across growing seasons",
                "benefits": [
                    "Improves soil structure",
                    "Reduces pest and disease pressure",
                    "Increases nutrient availability",
                    "Disrupts pest and weed cycles",
                    "Reduces reliance on synthetic inputs"
                ],
                "crop_compatibility": {
                    "Sorghum": ["Legumes", "Brassicas"],
                    "Corn": ["Soybeans", "Small grains", "Forages"],
                    "Soybeans": ["Corn", "Small grains"],
                    "Wheat": ["Legumes", "Corn"],
                    "default": ["Legumes"]
                },
                "implementation": "Plan a 3-5 year crop rotation sequence considering farm goals and market demands.",
                "timeframe": "Begin transition with next planting season.",
                "cost_estimate": "Low (Primarily planning costs)",
                "resources": [
                    "ATTRA Crop Rotation Planning Manual",
                    "Cornell University Crop Rotation Guide"
                ]
            },
            "conservation_tillage": {
                "name": "Conservation Tillage",
                "description": "Reduced or no-till approaches that leave crop residue on the soil surface",
                "benefits": [
                    "Minimizes soil erosion",
                    "Preserves soil moisture",
                    "Reduces fuel and labor costs",
                    "Improves soil organic matter",
                    "Sequesters carbon"
                ],
                "crop_compatibility": {
                    "all": "Compatible with most crops with proper management"
                },
                "implementation": "Transition gradually from conventional tillage to reduced tillage to no-till.",
                "timeframe": "1-3 year transition period recommended.",
                "cost_estimate": "Medium initially (Equipment modifications: $5,000-15,000), Low long-term",
                "resources": [
                    "NRCS Conservation Tillage Guide",
                    "No-Till Farmer Resources"
                ]
            },
            "integrated_pest_management": {
                "name": "Integrated Pest Management (IPM)",
                "description": "Ecosystem-based approach to pest control using multiple techniques",
                "benefits": [
                    "Reduces pesticide use",
                    "Lowers environmental impact",
                    "Manages pest resistance",
                    "Cost-effective long term",
                    "Preserves beneficial organisms"
                ],
                "implementation": "Begin with monitoring and identification, establish thresholds, use cultural controls first, biological controls second, and chemical controls as last resort.",
                "timeframe": "Implement monitoring immediately, develop full program over 1-2 growing seasons.",
                "cost_estimate": "Medium (Training and initial setup: $1,000-3,000 per farm)",
                "resources": [
                    "IPM Institute of North America",
                    "University Extension IPM Programs"
                ]
            },
            "buffer_strips": {
                "name": "Buffer Strips",
                "description": "Permanent vegetation strips between fields and water bodies",
                "benefits": [
                    "Reduces soil erosion",
                    "Filters runoff",
                    "Creates wildlife habitat",
                    "Protects water quality",
                    "May qualify for conservation programs"
                ],
                "implementation": "Establish 30-100 foot permanent vegetation zones along waterways and field edges.",
                "timeframe": "Plant during appropriate season for your region, establishment takes 1-2 years.",
                "cost_estimate": "Medium (Installation: $300-500 per acre, may qualify for cost-share programs)",
                "resources": [
                    "NRCS Buffer Strips Practice Guide",
                    "Conservation Reserve Program resources"
                ]
            }
        }
    
    def get_recommendations(
        self,
        crop_type: Optional[str] = None,
        soil_erosion_risk: Optional[str] = None,
        disease_present: Optional[bool] = None,
        field_location: Optional[Dict[str, float]] = None,
        current_practices: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate sustainable farming practice recommendations
        
        Args:
            crop_type: Type of crop being grown
            soil_erosion_risk: Level of soil erosion risk (low, medium, high)
            disease_present: Whether disease has been detected
            field_location: Geolocation of the field
            current_practices: List of practices already implemented
            
        Returns:
            List of recommended practices with details
        """
        recommendations = []
        
        # Default to empty list if no current practices provided
        if current_practices is None:
            current_practices = []
        
        # Convert current practices to lowercase for comparison
        current_practices_lower = [p.lower() for p in current_practices]
        
        # Prioritize recommendations based on inputs
        if soil_erosion_risk == "high":
            # Prioritize erosion control practices
            priority_practices = ["conservation_tillage", "cover_crops", "buffer_strips"]
        elif disease_present:
            # Prioritize disease management practices
            priority_practices = ["crop_rotation", "integrated_pest_management"]
        else:
            # Default priority
            priority_practices = ["cover_crops", "crop_rotation", "conservation_tillage"]
        
        # Add all other practices not in priority
        all_practice_keys = list(self.practices_database.keys())
        for practice in priority_practices:
            if practice in all_practice_keys:
                all_practice_keys.remove(practice)
        
        # Combine lists with priority practices first
        ordered_practices = priority_practices + all_practice_keys
        
        # Generate recommendations
        for practice_key in ordered_practices:
            # Skip if already implemented
            if practice_key in current_practices_lower or self.practices_database[practice_key]["name"].lower() in current_practices_lower:
                continue
                
            practice = self.practices_database[practice_key]
            recommendation = {
                "id": practice_key,
                "name": practice["name"],
                "description": practice["description"],
                "benefits": practice.get("benefits", []),
                "implementation": practice.get("implementation", ""),
                "timeframe": practice.get("timeframe", ""),
                "cost_estimate": practice.get("cost_estimate", "Varies"),
                "resources": practice.get("resources", []),
                "priority": 1 if practice_key in priority_practices else 2
            }
            
            # Add crop-specific information if available
            if crop_type and "crop_compatibility" in practice:
                compat = practice["crop_compatibility"]
                if crop_type in compat:
                    recommendation["crop_specific"] = compat[crop_type]
                elif "default" in compat:
                    recommendation["crop_specific"] = compat["default"]
                    
            recommendations.append(recommendation)
        
        # Sort by priority
        recommendations.sort(key=lambda x: x["priority"])
        
        return recommendations
    
    def get_all_practices(self) -> List[Dict[str, Any]]:
        """
        Get all available sustainable practices
        
        Returns:
            List of all practices with details
        """
        practices = []
        
        for practice_key, practice_data in self.practices_database.items():
            practice = {
                "id": practice_key,
                "name": practice_data["name"],
                "description": practice_data["description"],
                "benefits": practice_data.get("benefits", [])
            }
            practices.append(practice)
            
        return practices