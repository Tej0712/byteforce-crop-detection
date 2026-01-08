# import requests
# import os
# import logging
# from dotenv import load_dotenv

# # Set up logging
# logging.basicConfig(level=logging.INFO, 
#                     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
# logger = logging.getLogger(__name__)

# # Load .env variables
# load_dotenv()

# # Read API Key from .env file
# API_KEY = os.getenv("PERENUAL_API_KEY")
# BASE_URL = "https://perenual.com/api"

# class PerenualAPI:
#     """Class to handle interactions with the Perenual API."""
    
#     def __init__(self, api_key=None):
#         """Initialize with API key."""
#         self.api_key = api_key or API_KEY
#         if not self.api_key:
#             logger.warning("API key is missing. Check .env file.")
    
#     def _make_request(self, endpoint, params=None):
#         """Make a request to the API with error handling."""
#         if not self.api_key:
#             return {"error": "API key is missing. Check .env file."}
        
#         if params is None:
#             params = {}
        
#         # Add API key to params
#         params["key"] = self.api_key
        
#         try:
#             response = requests.get(f"{BASE_URL}/{endpoint}", params=params)
#             response.raise_for_status()  # Raise exception for 4XX/5XX responses
#             return response.json()
#         except requests.exceptions.RequestException as e:
#             logger.error(f"API request error: {e}")
#             return {"error": f"Failed to fetch data: {str(e)}"}
    
#     def get_species_list(self, query=None, page=1, edible=None, poisonous=None, 
#                          cycle=None, watering=None, sunlight=None, indoor=None):
#         """
#         Get list of plant species with optional filters.
        
#         Args:
#             query (str): Search query for plant names
#             page (int): Page number for pagination
#             edible (bool): Filter for edible plants
#             poisonous (bool): Filter for poisonous plants
#             cycle (str): Plant cycle (perennial, annual, etc.)
#             watering (str): Watering frequency (frequent, average, minimum, none)
#             sunlight (str): Sunlight requirements (full_shade, part_shade, etc.)
#             indoor (bool): Filter for indoor plants
            
#         Returns:
#             dict: JSON response from API
#         """
#         params = {"page": page}
        
#         if query:
#             params["q"] = query
#         if edible is not None:
#             params["edible"] = 1 if edible else 0
#         if poisonous is not None:
#             params["poisonous"] = 1 if poisonous else 0
#         if cycle:
#             params["cycle"] = cycle
#         if watering:
#             params["watering"] = watering
#         if sunlight:
#             params["sunlight"] = sunlight
#         if indoor is not None:
#             params["indoor"] = 1 if indoor else 0
            
#         return self._make_request("species-list", params)
    
#     def get_species_details(self, species_id):
#         """
#         Get detailed information about a specific plant species.
        
#         Args:
#             species_id (int): ID of the plant species
            
#         Returns:
#             dict: JSON response from API with plant details
#         """
#         return self._make_request(f"species/details/{species_id}")
    
#     def get_disease_list(self, query=None, disease_id=None, page=1):
#         """
#         Get list of plant diseases with optional filters.
        
#         Args:
#             query (str): Search query for disease names
#             disease_id (int): Specific disease ID
#             page (int): Page number for pagination
            
#         Returns:
#             dict: JSON response from API
#         """
#         params = {"page": page}
        
#         if query:
#             params["q"] = query
#         if disease_id:
#             params["id"] = disease_id
            
#         return self._make_request("pest-disease-list", params)
    
#     def get_care_guides(self, species_id=None, query=None, guide_type=None, page=1):
#         """
#         Get plant care guides with optional filters.
        
#         Args:
#             species_id (int): ID of the plant species
#             query (str): Search query for plant names
#             guide_type (str): Type of guide (watering, sunlight, etc.)
#             page (int): Page number for pagination
            
#         Returns:
#             dict: JSON response from API
#         """
#         params = {"page": page}
        
#         if species_id:
#             params["species_id"] = species_id
#         if query:
#             params["q"] = query
#         if guide_type:
#             params["type"] = guide_type
            
#         return self._make_request("species-care-guide-list", params)
    
#     def get_plant_recommendations(self, disease_name):
#         """
#         Get treatment and prevention recommendations for a plant disease.
#         This combines local knowledge with API data if available.
        
#         Args:
#             disease_name (str): Name of the disease
            
#         Returns:
#             dict: Treatment and prevention recommendations
#         """
#         # Try to find disease info in the API
#         disease_info = None
        
#         # Search for disease in the API
#         disease_data = self.get_disease_list(query=disease_name)
#         if "data" in disease_data and disease_data["data"]:
#             # Found matching disease
#             disease_info = disease_data["data"][0]
        
#         # Default recommendations
#         treatment = {
#             "treatment": "Consult with a local agricultural extension service for specific treatment recommendations.",
#             "prevention": [
#                 "Crop rotation",
#                 "Use disease-resistant varieties",
#                 "Proper plant spacing for good air circulation",
#                 "Avoid overhead irrigation",
#                 "Remove and destroy infected plant material"
#             ]
#         }
        
#         # Update with API data if available
#         if disease_info and disease_info.get("solution"):
#             treatment["treatment"] = disease_info["solution"]
        
#         # Common disease treatments
#         disease_treatments = {
#             "Powdery Mildew": {
#                 "treatment": "Apply fungicides containing sulfur, neem oil, or potassium bicarbonate. For organic control, mix 1 tablespoon of baking soda with 1 tablespoon of vegetable oil and 1 teaspoon of liquid soap in 1 gallon of water and spray on plants.",
#                 "prevention": [
#                     "Ensure good air circulation between plants",
#                     "Avoid overhead watering",
#                     "Plant resistant varieties",
#                     "Remove and destroy infected plant parts"
#                 ]
#             },
#             "Rust": {
#                 "treatment": "Apply fungicide with active ingredients like azoxystrobin, pyraclostrobin, or propiconazole. Remove heavily infected plant parts.",
#                 "prevention": [
#                     "Plant resistant varieties",
#                     "Rotate crops",
#                     "Improve air circulation",
#                     "Remove infected plant debris"
#                 ]
#             },
#             "Leaf Spot": {
#                 "treatment": "Apply appropriate fungicides. For organic control, use copper-based fungicides or neem oil.",
#                 "prevention": [
#                     "Crop rotation with non-host crops",
#                     "Proper field drainage",
#                     "Resistant varieties",
#                     "Proper spacing for air circulation"
#                 ]
#             },
#             "Blight": {
#                 "treatment": "Apply copper-based fungicides or other appropriate fungicides based on the specific type of blight. Remove and destroy infected plant material.",
#                 "prevention": [
#                     "Use certified disease-free seeds or plants",
#                     "Practice crop rotation",
#                     "Water at the base of plants",
#                     "Ensure proper spacing between plants"
#                 ]
#             },
#             "Aphids": {
#                 "treatment": "Spray plants with strong water jets to knock off aphids. Apply insecticidal soap, neem oil, or appropriate insecticides for severe infestations.",
#                 "prevention": [
#                     "Encourage beneficial insects like ladybugs",
#                     "Use reflective mulch",
#                     "Plant trap crops",
#                     "Monitor plants regularly for early detection"
#                 ]
#             }
#         }
        
#         # Check for partial matches
#         for key, value in disease_treatments.items():
#             if key.lower() in disease_name.lower() or disease_name.lower() in key.lower():
#                 return value
        
#         return treatment


# # Example usage
# def get_plant_disease_info(plant_name):
#     """Legacy function for backward compatibility."""
#     api = PerenualAPI()
#     return api.get_species_list(query=plant_name)

# if __name__ == "__main__":
#     api = PerenualAPI()
    
#     # Example: Get plant information
#     plant = "Tomato"
#     print(f"Searching for {plant}...")
#     data = api.get_species_list(query=plant)
#     print(data)
    
#     # Example: Get disease information
#     print("\nSearching for plant diseases...")
#     diseases = api.get_disease_list(page=1)
#     if "data" in diseases and diseases["data"]:
#         print(f"Found {len(diseases['data'])} diseases")
#         print(f"First disease: {diseases['data'][0]['common_name']}")