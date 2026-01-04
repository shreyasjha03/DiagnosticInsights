from pydantic import BaseModel
from typing import List, Optional, Dict

class MedicalPackageResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    min_age: int
    max_age: int
    medical_tests: Dict[str, List[str]]

    class Config:
        from_attributes = True 