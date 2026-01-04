from typing import Optional, List
from pydantic import BaseModel, Field
import re

class ApplicantBase(BaseModel):
    first_name: str
    last_name: str
    age: int = Field(gt=0, lt=120)
    gender: str
    aadhaar_number: str = Field(pattern=r'^\d{12}$')  # 12-digit Aadhaar number
    adverse_medical_history: bool = False
    selected_package_id: int  # Make package selection required

class ApplicantCreate(ApplicantBase):
    pass

class ApplicantUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    age: Optional[int] = Field(None, gt=0, lt=120)
    gender: Optional[str] = None
    adverse_medical_history: Optional[bool] = None
    selected_package_id: Optional[int] = None

class Document(BaseModel):
    id: int
    file_name: str
    file_path: str
    file_type: str
    summary: Optional[str] = None
    abnormalities: Optional[str] = None
    risk_factors: Optional[str] = None

    class Config:
        from_attributes = True

class FolderAnalysis(BaseModel):
    id: int
    missing_tests: List[str]
    completed_tests: List[str]
    overall_summary: Optional[str] = None
    overall_risk_assessment: Optional[dict] = None

    class Config:
        from_attributes = True

class Applicant(ApplicantBase):
    id: int
    documents: List[Document] = []
    folder_analysis: Optional[FolderAnalysis] = None

    @property
    def folder_name(self) -> str:
        return f"{self.first_name}_{self.last_name}_{self.age}_{self.aadhaar_number[-4:]}"

    class Config:
        from_attributes = True 