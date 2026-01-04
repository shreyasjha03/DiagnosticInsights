# Import models in dependency order
from app.models.medical_package import MedicalPackage  # No dependencies
from app.models.folder_analysis import FolderAnalysis  # No dependencies
from app.models.applicant import Applicant            # Depends on MedicalPackage and FolderAnalysis
from app.models.document import Document              # Depends on Applicant
from app.models.ai_prompt import AIPrompt             # No dependencies

# This makes the models available when importing from app.models
__all__ = [
    "MedicalPackage",
    "FolderAnalysis",
    "Applicant",
    "Document",
    "AIPrompt"
]

# Now all models are registered with SQLAlchemy 