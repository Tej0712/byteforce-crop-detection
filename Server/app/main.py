from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import sys

# Add the parent directory to the path
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

# Import routes - update these imports to use relative imports
from app.routes.predict import router as predict_router
from app.routes.plants import router as plants_router
from app.routes.diseases import router as diseases_router

app = FastAPI(
    title="Plant Information and Disease API",
    description="API for providing plant information and disease detection using Perenual API",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(predict_router, prefix="/api/predict", tags=["Prediction"])
app.include_router(plants_router, prefix="/api/plants", tags=["Plants"])
app.include_router(diseases_router, prefix="/api/diseases", tags=["Diseases"])

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Plant Information and Disease API is running",
        "docs": "/docs",
        "endpoints": {
            "predict": "/api/predict - Plant analysis endpoints",
            "plants": "/api/plants - Plant information endpoints",
            "diseases": "/api/diseases - Disease information endpoints"
        }
    }

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)