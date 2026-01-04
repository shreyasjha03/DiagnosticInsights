from app.api.endpoints.applicants import router as applicants_router
from app.api.endpoints.documents import router as documents_router
from app.api.endpoints.doctors import router as doctors_router
from app.api.endpoints.medical_packages import router as medical_packages_router

__all__ = [
    "applicants_router",
    "documents_router",
    "doctors_router",
    "medical_packages_router"
] 