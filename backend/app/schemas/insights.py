from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class DocumentInsight(BaseModel):
    document_id: int
    summary: str
    abnormalities: Optional[List[str]] = None
    risk_factors: Optional[List[str]] = None

class FolderInsight(BaseModel):
    folder_name: str
    abnormalities: List[str]
    underwriter_suggestion: str
    missing_documents: List[str]
    risk_assessment: Dict[str, Any] 