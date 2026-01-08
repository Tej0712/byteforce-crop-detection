from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Request
from fastapi.responses import StreamingResponse
from typing import List, Optional
import io
from datetime import datetime

from ..services.reports.pdf_generator import PDFGenerator
from ..services.reports.csv_exporter import CSVExporter

# Import your database models and dependencies
# from ..database import get_db
# from ..models import PredictionModel, TreatmentModel

router = APIRouter(
    prefix="/api/reports",
    tags=["reports"],
    responses={404: {"description": "Not found"}},
)

# Initialize services
pdf_generator = PDFGenerator()
csv_exporter = CSVExporter()

@router.get("/export/pdf/{prediction_id}")
async def export_prediction_as_pdf(
    prediction_id: str,
    # db: Session = Depends(get_db)
):
    """
    Export a prediction result as PDF
    """
    try:
        # In a real app, you'd fetch data from the database
        # prediction = db.query(PredictionModel).filter(PredictionModel.id == prediction_id).first()
        # if not prediction:
        #     raise HTTPException(status_code=404, detail="Prediction not found")
        
        # For demonstration, we'll use mock data
        prediction_result = {
            "disease_name": "Leaf Rust",
            "confidence": 95.7,
            "crop_type": "Sorghum",
            "timestamp": datetime.now().isoformat()
        }
        
        treatments = [
            {
                "name": "Fungicide Application",
                "application": "Foliar spray",
                "timing": "Within 7 days"
            },
            {
                "name": "Crop Rotation",
                "application": "Next growing season",
                "timing": "After harvest"
            }
        ]
        
        # Generate PDF report
        pdf_content = pdf_generator.generate_report(
            prediction_result=prediction_result,
            treatments=treatments
        )
        
        # Return PDF as downloadable file
        return StreamingResponse(
            io.BytesIO(pdf_content),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=crop_report_{prediction_id}.pdf"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating PDF: {str(e)}")

@router.get("/export/csv/{prediction_id}")
async def export_prediction_as_csv(
    prediction_id: str,
    include_history: bool = False,
    # db: Session = Depends(get_db)
):
    """
    Export a prediction result as CSV
    """
    try:
        # In a real app, you'd fetch data from the database
        # prediction = db.query(PredictionModel).filter(PredictionModel.id == prediction_id).first()
        # if not prediction:
        #     raise HTTPException(status_code=404, detail="Prediction not found")
        
        # Mock data for demonstration
        prediction_data = {
            "disease_name": "Leaf Rust",
            "confidence": 95.7,
            "crop_type": "Sorghum",
            "timestamp": datetime.now().isoformat(),
            "filename": "leaf_sample_123.jpg",
            "location": "Field A",
            "treatment": "Fungicide Application"
        }
        
        historical_data = None
        if include_history:
            # In a real app, fetch from database
            # historical_data = db.query(PredictionModel).filter(
            #     PredictionModel.user_id == prediction.user_id,
            #     PredictionModel.id != prediction_id
            # ).order_by(PredictionModel.created_at.desc()).limit(10).all()
            
            # Mock historical data
            historical_data = [
                {
                    "disease_name": "Anthracnose",
                    "confidence": 88.3,
                    "crop_type": "Sorghum",
                    "timestamp": "2023-08-15T14:30:00",
                    "filename": "leaf_sample_122.jpg",
                    "location": "Field B",
                    "treatment": "Fungicide Application"
                }
            ]
        
        # Generate CSV
        csv_content = csv_exporter.export_prediction_data(
            prediction_data=prediction_data,
            historical_data=historical_data
        )
        
        # Return CSV as downloadable file
        return StreamingResponse(
            io.BytesIO(csv_content),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=prediction_{prediction_id}.csv"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating CSV: {str(e)}")

@router.get("/export/treatment-schedule/{prediction_id}")
async def export_treatment_schedule(
    prediction_id: str,
    # db: Session = Depends(get_db)
):
    """
    Export treatment schedule as CSV
    """
    try:
        # In a real app, fetch from database
        # treatments = db.query(TreatmentModel).filter(
        #     TreatmentModel.prediction_id == prediction_id
        # ).all()
        
        # Mock treatment data
        treatments = [
            {
                "disease": "Leaf Rust",
                "name": "Fungicide Application",
                "application": "Foliar spray",
                "start_date": "2023-09-01",
                "end_date": "2023-09-07",
                "frequency": "Once",
                "notes": "Apply in early morning or late evening"
            },
            {
                "disease": "Leaf Rust",
                "name": "Field Monitoring",
                "application": "Visual inspection",
                "start_date": "2023-09-10",
                "end_date": "2023-09-30",
                "frequency": "Weekly",
                "notes": "Check for disease spread"
            }
        ]
        
        # Generate CSV
        csv_content = csv_exporter.export_treatment_schedule(treatments)
        
        # Return CSV as downloadable file
        return StreamingResponse(
            io.BytesIO(csv_content),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=treatment_schedule_{prediction_id}.csv"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating treatment schedule: {str(e)}")