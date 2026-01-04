from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Any
import logging

from app.db.session import get_db
from app.schemas.applicant import Applicant, ApplicantCreate, ApplicantUpdate
from app.models.applicant import Applicant as ApplicantModel
from app.services import applicant_service
from app.models.medical_package import MedicalPackage

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/", response_model=Applicant, status_code=status.HTTP_201_CREATED)
async def create_applicant(
    applicant: ApplicantCreate,
    db: Session = Depends(get_db)
):
    """Create a new applicant with selected package"""
    try:
        # First verify the package exists and age requirements
        package = db.query(MedicalPackage).filter(MedicalPackage.id == applicant.selected_package_id).first()
        if not package:
            raise HTTPException(status_code=404, detail="Medical package not found")
        
        # Verify age requirements
        if applicant.age < package.min_age or applicant.age > package.max_age:
            raise HTTPException(
                status_code=400, 
                detail=f"Applicant age {applicant.age} does not meet package requirements (min: {package.min_age}, max: {package.max_age})"
            )
        
        # Create applicant
        return applicant_service.create_applicant(db=db, applicant=applicant)
    
    except Exception as e:
        logger.error(f"Error creating applicant: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail=f"Error creating applicant: {str(e)}"
        )

@router.get("/{applicant_id}", response_model=Applicant)
def get_applicant(
    applicant_id: int,
    db: Session = Depends(get_db)
):
    """Get an applicant by ID"""
    db_applicant = applicant_service.get_applicant(db, applicant_id)
    if not db_applicant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Applicant not found"
        )
    return db_applicant

@router.get("/", response_model=List[Applicant])
def get_applicants(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get a list of applicants"""
    return applicant_service.get_applicants(db, skip, limit)

@router.put("/{applicant_id}", response_model=Applicant)
def update_applicant(
    applicant_id: int,
    applicant_data: ApplicantUpdate,
    db: Session = Depends(get_db)
):
    """Update an applicant's information"""
    db_applicant = applicant_service.update_applicant(db, applicant_id, applicant_data)
    if not db_applicant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Applicant not found"
        )
    return db_applicant

@router.delete("/{applicant_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_applicant(
    applicant_id: int,
    db: Session = Depends(get_db)
):
    """Delete an applicant"""
    success = applicant_service.delete_applicant(db, applicant_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Applicant not found"
        )
    return None 