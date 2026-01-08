"""
Gemini API integration routes for the Crop AI Dashboard.
This module provides routes for using Google's Gemini API to enhance
crop disease analysis with AI-powered insights.
"""

import os
import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import google.generativeai as genai
from dotenv import load_dotenv

# Configure logging
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Get API key from environment
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Configure the Gemini API
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    logger.warning("GEMINI_API_KEY not found in environment. Gemini API integration will not work.")

# Request and response models
class GeminiRequest(BaseModel):
    prompt: str
    model: str = "gemini-1.5-pro"
    maxTokens: int = 2048

class GeminiResponse(BaseModel):
    text: str

def setup_gemini_api_routes(app):
    """Setup routes for Gemini API integration."""
    router = APIRouter(tags=["gemini"])

    @router.post("/gemini/analyze", response_model=GeminiResponse)
    async def analyze_with_gemini(request: GeminiRequest):
        """
        Analyze agricultural data with Gemini AI.
        
        This endpoint sends a prompt to Google's Gemini API and returns
        AI-generated insights for crop disease treatment, focused on
        Iowa-specific agricultural conditions.
        """
        if not GEMINI_API_KEY:
            raise HTTPException(
                status_code=500, 
                detail="Gemini API key not configured. Please add GEMINI_API_KEY to your .env file."
            )
        
        try:
            # Set up the model
            model = genai.GenerativeModel(request.model)
            
            # Generate response
            response = model.generate_content(
                request.prompt,
                generation_config={
                    "max_output_tokens": request.maxTokens,
                    "temperature": 0.4,
                    "top_p": 0.8,
                    "top_k": 40
                }
            )
            
            # Return the generated text
            return GeminiResponse(text=response.text)
        
        except Exception as e:
            logger.error(f"Error calling Gemini API: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Error calling Gemini API: {str(e)}")

    # Add router to the app
    app.include_router(router, prefix="/api")