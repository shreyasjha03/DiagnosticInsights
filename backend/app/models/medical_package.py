from sqlalchemy import Column, Integer, String, Text, JSON
from sqlalchemy.orm import relationship
from app.db.session import Base

class MedicalPackage(Base):
    __tablename__ = "medical_packages"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    min_age = Column(Integer, nullable=False)
    max_age = Column(Integer, nullable=False)
    medical_tests = Column(JSON, nullable=False)  # List of required tests
    
    # Use string reference for relationship
    applicants = relationship("Applicant", back_populates="selected_package") 