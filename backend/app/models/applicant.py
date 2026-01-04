from sqlalchemy import Column, Integer, String, Boolean, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.db.session import Base

class Applicant(Base):
    __tablename__ = "applicants"
    
    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String, nullable=False)  # Split name into first and last
    last_name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String, nullable=False)
    aadhaar_number = Column(String, unique=True, nullable=False)
    adverse_medical_history = Column(Boolean, default=False)
    selected_package_id = Column(Integer, ForeignKey("medical_packages.id"), nullable=True)
    
    # Relationships
    selected_package = relationship("MedicalPackage", back_populates="applicants")
    documents = relationship("Document", back_populates="applicant")
    folder_analysis = relationship("FolderAnalysis", back_populates="applicant", uselist=False)
    
    @property
    def folder_name(self):
        """Generate folder name based on applicant details"""
        return f"{self.first_name}_{self.last_name}_{self.age}_{self.aadhaar_number[-4:]}" 