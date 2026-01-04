from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime

class TableData(BaseModel):
    parameter: str
    value: str
    unit: str
    normal_range: str
    is_within_range: bool

class DocumentBase(BaseModel):
    file_name: str
    file_path: str
    file_type: str
    applicant_id: int

class DocumentCreate(DocumentBase):
    pass

class DocumentUpdate(BaseModel):
    summary: Optional[str] = None
    abnormalities: Optional[str] = None
    risk_factors: Optional[str] = None
    test_types: Optional[List[str]] = None
    table_data: Optional[Dict[str, List[Dict[str, Any]]]] = None
    model_id: Optional[str] = None
    total_tokens: Optional[int] = None
    input_tokens: Optional[int] = None
    output_tokens: Optional[int] = None

class Document(DocumentBase):
    id: int
    upload_date: datetime
    test_types: Optional[List[str]] = None
    summary: Optional[str] = None
    abnormalities: Optional[str] = None
    risk_factors: Optional[str] = None
    table_data: Optional[Dict[str, List[Dict[str, Any]]]] = None
    model_id: Optional[str] = None
    total_tokens: Optional[int] = None
    input_tokens: Optional[int] = None
    output_tokens: Optional[int] = None
    analysis_date: Optional[datetime] = None

    class Config:
        from_attributes = True

class DocumentInDB(Document):
    pass

class FolderAnalysis(BaseModel):
    missing_tests: List[str]
    completed_tests: List[str]
    underwriter_comments: Optional[str] = None
    risk_assessment: Optional[str] = None
    recommendation: Optional[str] = None

    class Config:
        from_attributes = True

class FolderInsights(BaseModel):
    folder_name: str
    abnormalities: List[str]
    underwriter_suggestion: str
    missing_documents: List[str]

class DoctorRecommendation(BaseModel):
    Full_Name: str
    Years_of_Experience: int
    Consultation_Fees: int
    Hospital_or_Clinic_Name: str
    Hospital_or_Clinic_Address: str

class PatientInfo(BaseModel):
    patient_name: str
    location: str
    center: str
    doctor_required: str

class RecommendationResponse(BaseModel):
    document_id: int
    patient_info: PatientInfo
    doctor_recommendations: Dict[str, Any]

    class Config:
        from_attributes = False 