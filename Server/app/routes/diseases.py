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
async def search_diseases(
    q: Optional[str] = Query(None, description="Search query for disease names"),
    page: int = Query(1, description="Page number"),
    api_client: PerenualAPI = Depends(get_api_client)
):
    """
    Search for plant diseases in the Perenual API.
    
    Parameters:
    - q: Search query for disease names
    - page: Page number for pagination
    
    Returns:
    - List of diseases matching the search criteria
    """
    result = api_client.get_disease_list(query=q, page=page)
    
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])
    
    return result

@router.get("/{disease_id}")
async def get_disease_details(
    disease_id: int,
    api_client: PerenualAPI = Depends(get_api_client)
):
    """
    Get detailed information about a specific plant disease.
    
    Parameters:
    - disease_id: ID of the disease
    
    Returns:
    - Detailed disease information
    """
    result = api_client.get_disease_list(disease_id=disease_id)
    
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])
    
    # If the API returns a list, extract the first item (should be our disease)
    if "data" in result and result["data"]:
        return {"disease": result["data"][0]}
    else:
        raise HTTPException(status_code=404, detail="Disease not found")

@router.get("/treatment/{disease_name}")
async def get_disease_treatment(
    disease_name: str,
    api_client: PerenualAPI = Depends(get_api_client)
):
    """
    Get treatment recommendations for a specific plant disease.
    
    Parameters:
    - disease_name: Name of the disease
    
    Returns:
    - Treatment and prevention recommendations
    """
    treatment = api_client.get_plant_recommendations(disease_name)
    
    return {
        "disease_name": disease_name,
        "treatment": treatment
    }