import os
import uuid
from fastapi import UploadFile, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import aiofiles
from sqlalchemy import func
import sqlalchemy as sa

from app.models.document import Document
from app.models.applicant import Applicant
from app.schemas.document import DocumentCreate
from app.core.config import settings
from app.services.ai_service import analyze_document, analyze_folder, analyze_text_for_patient_info, get_model_for_task, load_document
from app.services.doctor_service import get_doctor_recommendations

async def save_uploaded_file(file: UploadFile, folder_name: Optional[str] = None) -> str:
    """Save an uploaded file to disk and return the file path"""
    # Create upload directory if it doesn't exist
    upload_dir = settings.UPLOAD_FOLDER
    if folder_name:
        upload_dir = os.path.join(upload_dir, folder_name)
    
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate a unique filename to prevent collisions
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(upload_dir, unique_filename)
    
    # Save the file
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    return file_path

async def upload_document(
    db: Session,
    file: UploadFile,
    applicant_id: int,
    test_type: Optional[str] = None
) -> Document:
    """Upload a document for an applicant"""
    
    # Validate file type
    allowed_types = ["application/pdf", "image/jpeg", "image/png"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed types: {', '.join(allowed_types)}"
        )
    
    # Get applicant to generate folder name
    applicant = db.query(Applicant).filter(Applicant.id == applicant_id).first()
    if not applicant:
        raise HTTPException(status_code=404, detail="Applicant not found")
    
    # Create nested folder structure:
    # uploads/
    #   ├── applicant_id/
    #   │   ├── test_type/
    #   │   │   └── document.pdf
    base_upload_dir = settings.UPLOAD_FOLDER
    applicant_dir = os.path.join(base_upload_dir, str(applicant_id))
    test_type_dir = os.path.join(applicant_dir, test_type if test_type else "other")
    
    # Create directories if they don't exist
    os.makedirs(test_type_dir, exist_ok=True)
    
    # Store the original filename
    original_filename = file.filename
    
    # Generate unique filename
    file_extension = os.path.splitext(original_filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(test_type_dir, unique_filename)
    
    # Save file
    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)
    
    # Create document record
    db_document = Document(
        applicant_id=applicant_id,
        file_name=original_filename,
        file_path=file_path,
        file_type=file.content_type,
        folder_name=str(applicant_id),  # Store applicant_id as folder name
        test_types=[test_type] if test_type else []
    )
    
    db.add(db_document)
    db.commit()
    db.refresh(db_document)
    
    # Generate document insights using AI
    insights = await analyze_document(db, db_document)
    
    # Update document with insights
    if insights:
        db_document.test_types = insights.get("test_types", [])
        db_document.summary = insights.get("summary")
        db_document.abnormalities = insights.get("abnormalities")
        db_document.risk_factors = insights.get("risk_factors")
        db_document.table_data = insights.get("table_data")
        db.commit()
    
    return db_document

async def upload_multiple_documents(
    db: Session, 
    files: List[UploadFile], 
    applicant_id: int, 
    folder_name: Optional[str] = None
) -> List[Document]:
    """Upload multiple documents for an applicant"""
    documents = []
    for file in files:
        document = await upload_document(db, file, applicant_id, folder_name)
        documents.append(document)
    
    # If folder is specified, generate folder-level insights
    if folder_name and documents:
        await analyze_folder(db, applicant_id, folder_name)
    
    return documents

def get_document(db: Session, document_id: int) -> Optional[Document]:
    """Get a document by ID"""
    return db.query(Document).filter(Document.id == document_id).first()

def get_applicant_documents(db: Session, applicant_id: int) -> List[Document]:
    """Get all documents for an applicant"""
    return db.query(Document).filter(Document.applicant_id == applicant_id).all()

def get_category_documents(
    db: Session, 
    applicant_id: int, 
    test_types: List[str]
) -> List[Document]:
    """Get all documents with any of the specified test types for an applicant"""
    # Convert test_types to uppercase for consistent comparison
    test_types = [t.upper() for t in test_types]
    print(f"Searching for test types: {test_types}")
    
    # First get all documents for the applicant to check their test_types
    documents = db.query(Document).filter(Document.applicant_id == applicant_id).all()
    print(f"Found {len(documents)} documents for applicant {applicant_id}")
    for doc in documents:
        print(f"Document {doc.id} test_types: {doc.test_types}")
    
    # Filter documents that have any of the requested test types
    matching_docs = []
    for doc in documents:
        if doc.test_types:  # Check if test_types is not None
            doc_test_types = [t.upper() for t in doc.test_types]
            if any(test_type in doc_test_types for test_type in test_types):
                matching_docs.append(doc)
    
    print(f"Found {len(matching_docs)} matching documents")
    return matching_docs

async def process_doctor_recommendations(
    db: Session,
    document_id: int
) -> Dict[str, Any]:
    """Process a document to extract text, generate patient info, and create doctor recommendations"""
    # Get the document
    document = get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # First extract and save the text
    extracted_text = None
    try:
        # Load document
        docs = load_document(document.file_path)
        document_content = "\n".join([doc.page_content for doc in docs])
        extracted_text = document_content
        
        # Create nested output directory structure:
        # output/
        #   ├── applicant_id/
        #   │   ├── text/
        #   │   │   └── document_name.txt
        #   │   ├── patient_info/
        #   │   │   └── document_name.json
        #   │   └── insights/
        #   │       └── document_name.json
        script_dir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        base_output_dir = os.path.join(script_dir, "output")
        applicant_output_dir = os.path.join(base_output_dir, str(document.applicant_id))
        
        # Create directories for different types of output
        text_dir = os.path.join(applicant_output_dir, "text")
        patient_info_dir = os.path.join(applicant_output_dir, "patient_info")
        insights_dir = os.path.join(applicant_output_dir, "insights")
        
        os.makedirs(text_dir, exist_ok=True)
        os.makedirs(patient_info_dir, exist_ok=True)
        os.makedirs(insights_dir, exist_ok=True)
        
        # Use the original document name for the output files
        safe_filename = document.file_name.replace('/', '_').replace('\\', '_')
        safe_filename = os.path.splitext(safe_filename)[0]  # Remove extension
        
        # Save extracted text
        text_file_path = os.path.join(text_dir, f"{safe_filename}.txt")
        with open(text_file_path, "w", encoding="utf-8") as f:
            f.write(document_content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error extracting text: {str(e)}")
    
    # Analyze the extracted text for patient information
    if not extracted_text:
        raise HTTPException(status_code=500, detail="Failed to extract text from document")
    
    try:
        # Get model type for patient info extraction
        model_type = get_model_for_task("patient_info_extraction")
        
        # Extract patient info
        patient_info = await analyze_text_for_patient_info(extracted_text, document.file_name, model_type)
        
        # Save patient info to JSON file
        patient_info_file = os.path.join(patient_info_dir, f"{safe_filename}.json")
        
        # Get doctor recommendations based on patient info
        doctor_recommendations = await get_doctor_recommendations(patient_info_file)
        
        # Save insights to JSON file
        insights_file = os.path.join(insights_dir, f"{safe_filename}.json")
        
        # Return response in format expected by RecommendationResponse schema
        return {
            "document_id": document.id,
            "patient_info": {
                "patient_name": patient_info["patient_name"],
                "location": patient_info["location"],
                "center": patient_info["center"],
                "doctor_required": patient_info["doctor_required"]
            },
            "doctor_recommendations": doctor_recommendations
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing doctor recommendations: {str(e)}") 