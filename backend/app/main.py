import logging
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware

from app.api.endpoints import (
    applicants_router,
    documents_router,
    doctors_router,
    medical_packages_router
)
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
import os

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Remove the create_all call since we handle it in start.py
# Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Set up CORS
origins = [
    "http://localhost:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:3001",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(
    applicants_router,
    prefix=f"{settings.API_V1_STR}/applicants",
    tags=["applicants"]
)

app.include_router(
    documents_router,
    prefix=f"{settings.API_V1_STR}/documents",
    tags=["documents"]
)

app.include_router(
    doctors_router,
    prefix=f"{settings.API_V1_STR}/doctors",
    tags=["doctors"]
)

app.include_router(
    medical_packages_router,
    prefix=f"{settings.API_V1_STR}/medical-packages",
    tags=["medical-packages"]
)

@app.get("/")
def root():
    return {"message": "Welcome to Insurance Applicant Onboarding API"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/health/doctor-recommendations")
def doctor_recommendations_health():
    """Health check for doctor recommendation service"""
    serper_key = os.getenv("SERPER_API_KEY", "")
    openai_key = os.getenv("OPENAI_API_KEY", "")
    gemini_key = os.getenv("GEMINI_API_KEY", "")
    
    has_serper_key = bool(serper_key)
    has_openai_key = bool(openai_key)
    has_gemini_key = bool(gemini_key)
    
    # Check if the required directories exist
    output_dir = os.path.join(os.getcwd(), "output")
    doctor_rec_dir = os.path.join(output_dir, "doctor_recommendations")
    
    has_output_dir = os.path.exists(output_dir)
    has_doctor_rec_dir = os.path.exists(doctor_rec_dir)
    
    # Model allocation info
    model_allocation = {
        "document_analysis": "gemini",
        "patient_info_extraction": "gemini",
        "folder_analysis": "gemini",
        "doctor_research": "openai",
        "doctor_reporting": "openai"
    }
    
    # Service status
    service_status = "healthy"
    if not has_openai_key:
        service_status = "degraded - missing OpenAI key for doctor recommendations"
    elif not has_gemini_key:
        service_status = "degraded - missing Gemini key for document analysis"
    elif not has_serper_key:
        service_status = "degraded - missing Serper key for doctor search"
    
    return {
        "status": service_status,
        "details": {
            "api_keys": {
                "has_serper_key": has_serper_key,
                "has_openai_key": has_openai_key,
                "has_gemini_key": has_gemini_key
            },
            "directories": {
                "has_output_directory": has_output_dir,
                "has_doctor_recommendations_directory": has_doctor_rec_dir
            },
            "model_allocation": model_allocation
        }
    } 