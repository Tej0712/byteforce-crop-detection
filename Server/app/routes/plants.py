from fastapi import APIRouter, Query, HTTPException, Depends
from typing import Optional
import os
import sys
import logging

# Add the parent directory to the path
parent_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

# Import API client
from Model.perenual_api import PerenualAPI

# Set up logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

router = APIRouter()

# Dependency to get API client
def get_api_client():
    return PerenualAPI()

@router.get("/search")
async def search_plants(
    q: str = Query(..., description="Search query for plant names"),
    page: int = Query(1, description="Page number"),
    edible: Optional[bool] = Query(None, description="Filter for edible plants"),
    poisonous: Optional[bool] = Query(None, description="Filter for poisonous plants"),
    indoor: Optional[bool] = Query(None, description="Filter for indoor plants"),
    cycle: Optional[str] = Query(None, description="Plant cycle (perennial, annual, etc.)"),
    watering: Optional[str] = Query(None, description="Watering frequency"),
    sunlight: Optional[str] = Query(None, description="Sunlight requirements"),
    api_client: PerenualAPI = Depends(get_api_client)
):
    """
    Search for plants in the Perenual API.
    
    Parameters:
    - q: Search query for plant names
    - page: Page number for pagination
    - edible: Filter for edible plants
    - poisonous: Filter for poisonous plants
    - indoor: Filter for indoor plants
    - cycle: Plant cycle (perennial, annual, biennial, biannual)
    - watering: Watering frequency (frequent, average, minimum, none)
    - sunlight: Sunlight requirements (full_shade, part_shade, sun-part_shade, full_sun)
    
    Returns:
    - List of plants matching the search criteria
    """
    result = api_client.get_species_list(
        query=q,
        page=page,
        edible=edible,
        poisonous=poisonous,
        cycle=cycle,
        watering=watering,
        sunlight=sunlight,
        indoor=indoor
    )
    
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])
    
    return result

@router.get("/{species_id}")
async def get_plant_details(
    species_id: int,
    api_client: PerenualAPI = Depends(get_api_client)
):
    """
    Get detailed information about a specific plant.
    
    Parameters:
    - species_id: ID of the plant species
    
    Returns:
    - Detailed plant information
    """
    result = api_client.get_species_details(species_id)
    
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])
    
    return result

@router.get("/guides")
async def get_care_guides(
    species_id: Optional[int] = Query(None, description="ID of the plant species"),
    q: Optional[str] = Query(None, description="Search query for plant names"),
    guide_type: Optional[str] = Query(None, description="Type of guide (watering, sunlight, etc.)"),
    page: int = Query(1, description="Page number"),
    api_client: PerenualAPI = Depends(get_api_client)
):
    """
    Get plant care guides from the Perenual API.
    
    Parameters:
    - species_id: ID of the plant species
    - q: Search query for plant names
    - guide_type: Type of guide (watering, sunlight, etc.)
    - page: Page number for pagination
    
    Returns:
    - Plant care guides matching the criteria
    """
    if not species_id and not q:
        raise HTTPException(status_code=400, detail="Either species_id or q parameter is required")
    
    result = api_client.get_care_guides(
        species_id=species_id,
        query=q,
        guide_type=guide_type,
        page=page
    )
    
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])
    
    return result

@router.get("/guides/{species_id}")
async def get_species_care_guide(
    species_id: int,
    guide_type: Optional[str] = Query(None, description="Type of guide (watering, sunlight, etc.)"),
    api_client: PerenualAPI = Depends(get_api_client)
):
    """
    Get care guides for a specific plant species.
    
    Parameters:
    - species_id: ID of the plant species
    - guide_type: Type of guide (watering, sunlight, etc.)
    
    Returns:
    - Care guides for the specified plant
    """
    result = api_client.get_care_guides(
        species_id=species_id,
        guide_type=guide_type
    )
    
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])
    
    return result