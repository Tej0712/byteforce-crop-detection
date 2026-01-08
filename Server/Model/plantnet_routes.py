import os
import base64
import json
from fastapi import APIRouter, Body, HTTPException
import requests
import logging
import tempfile

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router for API endpoints
router = APIRouter(prefix="/api", tags=["Plant API"])

# Get Plant.id API key
PLANTNET_API_KEY = os.getenv("PLANTNET_API_KEY", "2b10Y6eRLNO0vmTDINN2zOB1pu")

# Plant identification using Plant.id API
@router.post("/google-identify")
async def identify_plant(data: dict = Body(...)):
    """
    Identify plants using the PlantNet API from base64 encoded image.
    """
    if "image" not in data:
        raise HTTPException(status_code=400, detail="Image data missing")
    
    try:
        # Decode base64 image
        image_content = base64.b64decode(data["image"])
        
        # Create request for PlantNet API
        # API endpoint for PlantNet
        api_url = "https://my-api.plantnet.org/v2/identify/all"
        
        # Save image to temporary file for multipart upload
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
            temp_file.write(image_content)
            temp_path = temp_file.name
        
        # Prepare the request
        files = {'images': open(temp_path, 'rb')}
        params = {
            'api-key': PLANTNET_API_KEY,
            'include-related-images': 'true'
        }
        
        # Send request to PlantNet API
        logger.info("Sending request to PlantNet API")
        response = requests.post(api_url, files=files, params=params)
        
        # Clean up temporary file
        os.unlink(temp_path)
        
        logger.info(f"Response status: {response.status_code}")
        
        if response.status_code != 200:
            logger.error(f"PlantNet API error: {response.text}")
            raise HTTPException(status_code=response.status_code, 
                              detail=f"Error from PlantNet API: {response.text}")
        
        # Process the results
        plant_data = response.json()
        logger.info(f"PlantNet response keys: {plant_data.keys() if isinstance(plant_data, dict) else 'Not a dict'}")
        
        # Extract plant information
        best_match = None
        alternative_matches = []
        
        if 'results' in plant_data and len(plant_data['results']) > 0:
            # Sort results by score
            sorted_results = sorted(plant_data['results'], key=lambda x: x.get('score', 0), reverse=True)
            
            # Extract best match
            top_result = sorted_results[0]
            scientific_name = top_result.get('species', {}).get('scientificNameWithoutAuthor', 'Unknown')
            common_name = top_result.get('species', {}).get('commonNames', ['Unknown'])[0] if top_result.get('species', {}).get('commonNames') else scientific_name
            
            best_match = {
                "name": common_name,
                "confidence": top_result.get('score', 0.5),
                "scientificName": scientific_name,
                "description": f"Identified as {scientific_name} with {int(top_result.get('score', 0.5) * 100)}% confidence.",
                "image": top_result.get('images', [{}])[0].get('url') if top_result.get('images') else None
            }
            
            # Extract alternative matches
            for result in sorted_results[1:5]:  # Get up to 4 alternatives
                sci_name = result.get('species', {}).get('scientificNameWithoutAuthor', 'Unknown')
                comm_name = result.get('species', {}).get('commonNames', ['Unknown'])[0] if result.get('species', {}).get('commonNames') else sci_name
                
                alt_match = {
                    "name": comm_name,
                    "confidence": result.get('score', 0.3),
                    "scientificName": sci_name,
                    "image": result.get('images', [{}])[0].get('url') if result.get('images') else None
                }
                alternative_matches.append(alt_match)
        
        # If no match found, provide a fallback
        if not best_match:
            best_match = {
                "name": "Unknown Plant",
                "confidence": 0.0,
                "scientificName": "Not identified",
                "description": "The image could not be identified as a known plant species.",
                "image": None
            }
        
        # Add plant care information
        additional_info = get_plant_care_tips(best_match["name"], best_match["scientificName"])
        
        # Prepare the response
        result = {
            "plantDetails": {
                "bestMatch": best_match,
                "alternativeMatches": alternative_matches
            },
            "additionalInfo": additional_info
        }
        
        return result
        
    except Exception as e:
        logger.error(f"Error in PlantNet API: {e}")
        raise HTTPException(status_code=500, detail=f"PlantNet API error: {str(e)}")

# Plant search using PlantNet API
@router.post("/google-search")
async def search_plant(data: dict = Body(...)):
    """
    Search for plant information using plant name.
    """
    if "query" not in data:
        raise HTTPException(status_code=400, detail="Search query missing")
    
    try:
        plant_name = data["query"]
        
        # Use Wikipedia API to get information about the plant
        wiki_url = "https://en.wikipedia.org/api/rest_v1/page/summary/"
        search_term = plant_name.replace(" ", "_")
        
        response = requests.get(f"{wiki_url}{search_term}")
        
        results = []
        
        if response.status_code == 200:
            wiki_data = response.json()
            
            plant_info = {
                "name": wiki_data.get("title", plant_name),
                "description": wiki_data.get("extract", f"Information about {plant_name}")
            }
            
            if "thumbnail" in wiki_data and "source" in wiki_data["thumbnail"]:
                plant_info["image"] = wiki_data["thumbnail"]["source"]
            
            results.append(plant_info)
        else:
            # Fallback to basic response
            results.append({
                "name": plant_name,
                "description": f"Information about {plant_name}",
                "image": None
            })
        
        return {"results": results}
        
    except Exception as e:
        logger.error(f"Error in plant search: {e}")
        # Return fallback response
        return {
            "results": [{
                "name": data["query"],
                "description": f"Information about {data['query']}",
                "image": None
            }]
        }

def get_plant_care_tips(plant_name, scientific_name):
    """
    Get care tips for a plant based on its name.
    """
    # Try to determine the plant type based on its name or scientific name
    plant_name_lower = plant_name.lower()
    scientific_name_lower = scientific_name.lower()
    
    # Define plant categories
    categories = {
        "trees": ["tree", "shrub", "bush", "quercus", "acer", "pinus", "malus", "prunus"],
        "flowers": ["flower", "rose", "tulip", "lily", "daisy", "orchid", "rosa", "tulipa", "lilium"],
        "herbs": ["herb", "mint", "basil", "thyme", "sage", "mentha", "ocimum", "thymus", "salvia"],
        "vegetables": ["vegetable", "tomato", "pepper", "lettuce", "carrot", "solanum", "capsicum", "lactuca"],
        "fruits": ["fruit", "berry", "apple", "citrus", "pyrus", "malus", "citrus", "rubus"],
        "succulents": ["succulent", "cactus", "aloe", "jade", "crassula", "echeveria", "sedum"],
        "ferns": ["fern", "polypodiopsida", "pteridophyta"],
        "grasses": ["grass", "poaceae", "cyperaceae", "juncaceae"],
        "aquatic": ["aquatic", "water", "lily", "lotus", "nymphaea", "nelumbo"]
    }
    
    # Determine category
    plant_category = "generic"
    for category, keywords in categories.items():
        if any(keyword in plant_name_lower for keyword in keywords) or \
           any(keyword in scientific_name_lower for keyword in keywords):
            plant_category = category
            break
    
    # Care tips by category
    care_tips = {
        "trees": {
            "careInfo": "Water deeply but infrequently, about once a week during growing season. Mulch around the base to retain moisture and suppress weeds. Prune dead or diseased branches as needed. Young trees may need staking for support.",
            "uses": ["Shade", "Ornamental value", "Windbreak", "Habitat for wildlife", "Fruit production (for fruit trees)"]
        },
        "flowers": {
            "careInfo": "Water regularly, keeping soil moist but not soggy. Deadhead spent blooms to encourage more flowers. Most flowering plants benefit from fertilizer during the growing season. Provide appropriate sunlight based on specific needs.",
            "uses": ["Ornamental beauty", "Cut flowers", "Pollinator attraction", "Fragrance", "Garden aesthetics"]
        },
        "herbs": {
            "careInfo": "Most herbs prefer well-draining soil and moderate watering. Many herbs benefit from regular harvesting, which encourages bushier growth. Most herbs need at least 6 hours of sunlight daily. Avoid over-fertilizing, which can reduce flavor intensity.",
            "uses": ["Culinary", "Medicinal", "Aromatic", "Pest deterrent", "Tea making"]
        },
        "vegetables": {
            "careInfo": "Regular watering is essential, especially during fruit development. Apply balanced fertilizer according to specific vegetable needs. Monitor for pests and diseases regularly. Most vegetables need full sun (6-8 hours daily).",
            "uses": ["Food", "Nutrition", "Container gardening", "Companion planting", "Home vegetable gardens"]
        },
        "fruits": {
            "careInfo": "Fruit plants need full sun, regular watering, and good drainage. Annual pruning helps maintain shape and improves fruit production. Most fruit plants benefit from yearly fertilization. May need protection from frost during flowering.",
            "uses": ["Fresh eating", "Food preservation", "Ornamental value", "Wildlife food source", "Juicing"]
        },
        "succulents": {
            "careInfo": "Allow soil to dry completely between waterings. Provide bright light, often direct sunlight. Use well-draining soil specifically formulated for succulents and cacti. Protect from frost as most succulents are not cold-hardy.",
            "uses": ["Low-maintenance houseplants", "Drought-resistant landscaping", "Decorative arrangements", "Air purification", "Water conservation gardens"]
        },
        "ferns": {
            "careInfo": "Keep soil consistently moist. Most ferns prefer indirect light or shade. Provide high humidity by misting regularly or using a humidifier. Use rich, organic soil that retains moisture well.",
            "uses": ["Shade gardens", "Indoor plants", "Terrariums", "Woodland gardens", "Bathroom plants"]
        },
        "grasses": {
            "careInfo": "Most ornamental grasses are drought-tolerant once established. Cut back in late winter before new growth begins. Divide clumps every few years to maintain vigor. Generally low-maintenance plants.",
            "uses": ["Landscaping", "Erosion control", "Privacy screens", "Texture in garden design", "Wildlife habitat"]
        },
        "aquatic": {
            "careInfo": "Grow in water or very wet soil. Most water plants need full to partial sun. Use aquatic plant fertilizer tablets pushed into the soil. Protect tender water plants from frost in winter.",
            "uses": ["Water gardens", "Pond filtration", "Aquatic habitat", "Water oxygenation", "Decorative water features"]
        },
        "generic": {
            "careInfo": "Water when the top inch of soil feels dry. Most plants benefit from regular fertilizing during the growing season. Ensure adequate light based on the specific plant's needs. Monitor for pests and diseases regularly.",
            "uses": ["Ornamental value", "Environmental benefits", "Garden diversity", "Botanical interest"]
        }
    }
    
    return care_tips[plant_category]

# Add these routes to the main FastAPI app
def setup_google_api_routes(app):
    app.include_router(router)