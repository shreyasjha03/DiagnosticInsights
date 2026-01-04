from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from app.modules.doctor_finder.service import DoctorRecommendationService

router = APIRouter()
doctor_service = DoctorRecommendationService()

class PatientInfo(BaseModel):
    """Patient information for doctor recommendation."""
    location: str = Field(..., description="City or area where to find doctors")
    doctor_required: str = Field(..., description="Type of medical specialist needed")

class DoctorRecommendation(BaseModel):
    """Doctor recommendation information."""
    Full_Name: str
    Years_of_Experience: Optional[int] = None
    Consultation_Fees: Optional[int] = None
    Hospital_or_Clinic_Name: str
    Hospital_or_Clinic_Address: str

class DoctorRecommendationResponse(BaseModel):
    """Response containing doctor recommendations."""
    recommendations: List[DoctorRecommendation]
    system_note: Optional[str] = None
    is_fallback: Optional[bool] = None
    error: Optional[str] = None

@router.post("/recommendations", response_model=DoctorRecommendationResponse)
async def get_doctor_recommendations(patient_info: PatientInfo, background_tasks: BackgroundTasks):
    """
    Get doctor recommendations based on patient information.
    
    This endpoint searches for doctors based on the patient's location and the type of
    medical specialist required. It returns a list of doctor recommendations with their
    contact information and consultation details.
    
    Note: This endpoint may use cached results if the same search was performed recently.
    """
    try:
        # Get doctor recommendations
        recommendations = doctor_service.get_doctor_recommendations({
            "location": patient_info.location,
            "doctor_required": patient_info.doctor_required
        })
        
        if isinstance(recommendations, dict) and "error" in recommendations:
            return {"recommendations": [], "error": recommendations["error"]}
            
        return recommendations
        
    except ValueError as e:
        # Handle validation errors
        return {"recommendations": [], "error": str(e)}
    except Exception as e:
        # Handle other errors
        return {"recommendations": [], "error": f"Failed to get doctor recommendations: {str(e)}"}

@router.get("/specialties", response_model=List[str])
async def get_supported_specialties():
    """
    Get a list of supported doctor specialties.
    
    Returns a list of medical specialties that can be used with the doctor recommendation API.
    """
    return doctor_service.get_supported_specialties()

@router.post("/fix-recommendations", response_model=Dict)
async def fix_recommendation_files():
    """
    Fix malformed doctor recommendation files.
    
    This endpoint runs a process to fix any malformed doctor recommendation JSON files
    that may have been generated. It converts them to a standardized format that can
    be properly used by the frontend.
    
    Returns:
        Dictionary with the count of fixed files or an error message.
    """
    try:
        result = doctor_service.fix_recommendation_files()
        return result
    except Exception as e:
        return {"error": f"Failed to fix recommendation files: {str(e)}"} 