from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.medical_package import MedicalPackage
from app.schemas.medical_package import MedicalPackageResponse

router = APIRouter()

@router.get("/", response_model=List[MedicalPackageResponse])
def get_medical_packages(db: Session = Depends(get_db)):
    """Get all medical packages"""
    return db.query(MedicalPackage).all() 