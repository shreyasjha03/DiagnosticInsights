from sqlalchemy.orm import Session
from fastapi import HTTPException
from typing import Optional, List
from app.models.applicant import Applicant
from app.models.medical_package import MedicalPackage
from app.schemas.applicant import ApplicantCreate, ApplicantUpdate

def create_applicant(db: Session, applicant: ApplicantCreate) -> Applicant:
    """Create a new applicant"""
    # Check if package exists
    package = db.query(MedicalPackage).filter(MedicalPackage.id == applicant.selected_package_id).first()
    if not package:
        raise HTTPException(status_code=404, detail="Selected medical package not found")
    
    # Verify age requirements
    if applicant.age < package.min_age or applicant.age > package.max_age:
        raise HTTPException(
            status_code=400,
            detail=f"Applicant age {applicant.age} does not meet package requirements (min: {package.min_age}, max: {package.max_age})"
        )
    
    # Check for existing applicant with same Aadhaar
    existing = db.query(Applicant).filter(
        Applicant.aadhaar_number == applicant.aadhaar_number
    ).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Applicant with this Aadhaar number already exists"
        )
    
    db_applicant = Applicant(**applicant.dict())
    db.add(db_applicant)
    db.commit()
    db.refresh(db_applicant)
    return db_applicant

def get_applicant(db: Session, applicant_id: int) -> Optional[Applicant]:
    """Get an applicant by ID"""
    return db.query(Applicant).filter(Applicant.id == applicant_id).first()

def get_applicant_by_aadhaar(db: Session, aadhaar_number: str) -> Optional[Applicant]:
    """Get an applicant by Aadhaar number"""
    return db.query(Applicant).filter(Applicant.aadhaar_number == aadhaar_number).first()

def get_applicants(db: Session, skip: int = 0, limit: int = 100) -> List[Applicant]:
    """Get all applicants"""
    return db.query(Applicant).offset(skip).limit(limit).all()

def get_applicant_package(db: Session, applicant_id: int) -> Optional[MedicalPackage]:
    """Get the medical package for an applicant"""
    applicant = get_applicant(db, applicant_id)
    if not applicant or not applicant.selected_package_id:
        return None
    return db.query(MedicalPackage).filter(MedicalPackage.id == applicant.selected_package_id).first()

def update_applicant(db: Session, applicant_id: int, applicant_data: ApplicantUpdate) -> Optional[Applicant]:
    """Update an applicant's information"""
    db_applicant = get_applicant(db, applicant_id)
    if not db_applicant:
        return None
    
    update_data = applicant_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_applicant, key, value)
    
    db.commit()
    db.refresh(db_applicant)
    return db_applicant

def delete_applicant(db: Session, applicant_id: int) -> bool:
    """Delete an applicant"""
    db_applicant = get_applicant(db, applicant_id)
    if not db_applicant:
        return False
    
    db.delete(db_applicant)
    db.commit()
    return True 