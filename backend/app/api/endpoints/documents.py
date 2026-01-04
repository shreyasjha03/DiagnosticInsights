from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import logging
import json
from sqlalchemy import cast, String
from sqlalchemy.dialects.postgresql import ARRAY
import os
import zipfile
import tempfile
import shutil

from app.db.session import get_db
from app.schemas.document import Document, FolderAnalysis, RecommendationResponse
from app.services import document_service, applicant_service, ai_service
from app.services.ai_service import TestType
from app.models.applicant import Applicant
from app.models.medical_package import MedicalPackage
from app.models.document import Document as DocumentModel

router = APIRouter()

logger = logging.getLogger(__name__)

@router.post("/{applicant_id}/upload", response_model=Document)
async def upload_document(
    applicant_id: int,
    file: UploadFile = File(...),
    test_type: str = Form(...),
    db: Session = Depends(get_db)
):
    """Upload a document for an applicant"""
    try:
        # Get applicant
        applicant = db.query(Applicant).filter(Applicant.id == applicant_id).first()
        if not applicant:
            raise HTTPException(status_code=404, detail="Applicant not found")
        
        # Proceed with upload and analysis
        return await document_service.upload_document(
            db=db,
            file=file,
            applicant_id=applicant_id,
            test_type=test_type
        )
    except Exception as e:
        logger.error(f"Error uploading document: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail=f"Error uploading document: {str(e)}"
        )

@router.post("/{applicant_id}/upload-multiple", response_model=List[Document])
async def upload_multiple_documents(
    applicant_id: int,
    files: List[UploadFile] = File(...),
    test_type: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """Upload multiple documents for an applicant"""
    try:
        documents = []
        for file in files:
            doc = await document_service.upload_document(db, file, applicant_id, test_type)
            documents.append(doc)
        return documents
    except Exception as e:
        logger.error(f"Error uploading multiple documents: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail=f"Error processing documents: {str(e)}"
        )

@router.post("/upload-batch", response_model=List[Document])
async def upload_batch_documents(
    files: List[UploadFile],
    applicant_id: int,
    db: Session = Depends(get_db)
) -> List[Document]:
    """
    Upload multiple documents for an applicant.
    The system will automatically analyze each document to determine its test type.
    """
    try:
        # Validate applicant exists
        applicant = db.query(Applicant).filter(Applicant.id == applicant_id).first()
        if not applicant:
            raise HTTPException(status_code=404, detail="Applicant not found")

        # Upload and analyze each document
        uploaded_documents = []
        for file in files:
            # Upload document without specifying test type
            document = await document_service.upload_document(
                db=db,
                file=file,
                applicant_id=applicant_id
            )
            
            # The upload_document function will automatically:
            # 1. Save the file
            # 2. Create document record
            # 3. Analyze the document using AI to determine test types
            # 4. Extract insights like summary, abnormalities, risk factors
            
            uploaded_documents.append(document)

        # After all documents are uploaded, analyze the folder for comprehensive insights
        await document_service.analyze_folder(db, applicant_id)

        return uploaded_documents

    except Exception as e:
        logger.error(f"Error in batch upload: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing batch upload: {str(e)}"
        )

@router.post("/{applicant_id}/upload-zip", response_model=List[Document])
async def upload_zip_file(
    applicant_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a ZIP file containing multiple documents for an applicant"""
    try:
        # Check file type
        if not file.filename.endswith('.zip'):
            raise HTTPException(
                status_code=400,
                detail="File must be a ZIP archive"
            )
        
        # Get applicant
        applicant = db.query(Applicant).filter(Applicant.id == applicant_id).first()
        if not applicant:
            raise HTTPException(status_code=404, detail="Applicant not found")
        
        logger.info(f"Processing ZIP file upload for applicant {applicant_id}: {file.filename}")
        
        # Create a temporary directory to extract the ZIP file
        with tempfile.TemporaryDirectory() as temp_dir:
            # Save ZIP file to temporary location
            zip_path = os.path.join(temp_dir, "upload.zip")
            content = await file.read()
            with open(zip_path, "wb") as f:
                f.write(content)
            
            logger.info(f"Extracting ZIP file to temporary directory: {temp_dir}")
            # Extract the ZIP file
            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                zip_ref.extractall(temp_dir)
            
            # Get all supported files from the extracted content
            allowed_extensions = [".pdf", ".jpg", ".jpeg", ".png"]
            extracted_files = []
            
            # Scan for valid files
            for root, _, files in os.walk(temp_dir):
                for filename in files:
                    # Skip the original zip file
                    if filename == "upload.zip":
                        continue
                    
                    # Check if file has an allowed extension
                    ext = os.path.splitext(filename)[1].lower()
                    if ext in allowed_extensions:
                        file_path = os.path.join(root, filename)
                        logger.info(f"Found supported file in ZIP: {filename}")
                        
                        # Map file extension to content type
                        content_type = "application/pdf" if ext == ".pdf" else f"image/{ext[1:]}"
                        
                        # Create a temporary file that FastAPI's UploadFile can use
                        temp_file = tempfile.SpooledTemporaryFile()
                        with open(file_path, "rb") as f:
                            temp_file.write(f.read())
                        
                        # Reset file pointer
                        temp_file.seek(0)
                        
                        # Create UploadFile with correct parameters
                        # Note: FastAPI's UploadFile content_type is read-only, we need to use headers instead
                        uploaded_file = UploadFile(
                            filename=filename,
                            file=temp_file,
                        )
                        # Instead of setting content_type directly, we need to use the headers dictionary
                        # which is mutable and will be read by FastAPI
                        uploaded_file.headers = {"content-type": content_type}
                        
                        extracted_files.append((uploaded_file, file_path))
            
            if not extracted_files:
                logger.warning(f"No supported files found in ZIP archive: {file.filename}")
                raise HTTPException(
                    status_code=400,
                    detail="No supported files found in the ZIP archive"
                )
            
            logger.info(f"Found {len(extracted_files)} valid files in ZIP archive")
            
            # Upload and analyze each extracted file individually
            uploaded_documents = []
            for idx, (extracted_file, original_path) in enumerate(extracted_files, 1):
                try:
                    logger.info(f"Processing file {idx}/{len(extracted_files)}: {extracted_file.filename}")
                    
                    # Upload and process file
                    document = await document_service.upload_document(
                        db=db,
                        file=extracted_file,
                        applicant_id=applicant_id
                    )
                    
                    logger.info(f"File uploaded successfully: {document.id}")
                    
                    # Verify document analysis was successful
                    if not document.test_types:
                        logger.warning(f"No test types identified for document {document.id}: {document.file_name}")
                    else:
                        logger.info(f"Test types identified: {', '.join(document.test_types)}")
                    
                    if document.summary:
                        summary_len = len(document.summary)
                        logger.info(f"Document summary generated: {summary_len} characters")
                    
                    if document.abnormalities:
                        logger.info(f"Abnormalities detected: {document.abnormalities[:100]}...")
                    
                    if document.risk_factors:
                        logger.info(f"Risk factors identified: {document.risk_factors[:100]}...")
                    
                    # Add document to list of processed documents
                    uploaded_documents.append(document)
                    
                    # Force commit to ensure document is saved
                    db.commit()
                    
                except Exception as doc_err:
                    logger.error(f"Error processing {extracted_file.filename}: {str(doc_err)}")
                    import traceback
                    logger.error(traceback.format_exc())
                    # Continue with the next file even if this one fails
            
            # Only after all individual files are processed, perform the folder analysis
            # This gives a comprehensive view across all documents
            if uploaded_documents:
                logger.info(f"Running folder analysis for {len(uploaded_documents)} uploaded documents")
                try:
                    folder_analysis = await document_service.analyze_folder(db, applicant_id)
                    logger.info("Folder analysis completed successfully")
                    
                    # Log folder analysis results
                    if hasattr(folder_analysis, 'missing_tests') and folder_analysis.missing_tests:
                        logger.info(f"Missing tests: {', '.join(folder_analysis.missing_tests)}")
                    if hasattr(folder_analysis, 'completed_tests') and folder_analysis.completed_tests:
                        logger.info(f"Completed tests: {', '.join(folder_analysis.completed_tests)}")
                    if hasattr(folder_analysis, 'risk_assessment') and folder_analysis.risk_assessment:
                        logger.info(f"Risk assessment: {folder_analysis.risk_assessment}")
                except Exception as fa_err:
                    logger.error(f"Error during folder analysis: {str(fa_err)}")
                    import traceback
                    logger.error(traceback.format_exc())
                    # Continue even if folder analysis fails
            
            logger.info(f"ZIP processing complete. {len(uploaded_documents)} documents processed successfully.")
            return uploaded_documents
    except Exception as e:
        logger.error(f"Error processing ZIP archive: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail=f"Error processing ZIP archive: {str(e)}"
        )

@router.get("/{applicant_id}/required-tests", response_model=Dict[str, Any])
async def get_required_tests(
    applicant_id: int,
    db: Session = Depends(get_db)
):
    """Get list of required tests and their upload status for an applicant"""
    try:
        # Get applicant and package
        applicant = db.query(Applicant).filter(Applicant.id == applicant_id).first()
        if not applicant:
            raise HTTPException(status_code=404, detail="Applicant not found")
        
        if not applicant.selected_package_id:
            raise HTTPException(
                status_code=400,
                detail="Applicant has no selected package"
            )
        
        # Get package requirements
        package = db.query(MedicalPackage).filter(
            MedicalPackage.id == applicant.selected_package_id
        ).first()
        
        required_tests = package.medical_tests.get("test_name", [])
        
        # Get uploaded documents
        uploaded_docs = db.query(DocumentModel).filter(
            DocumentModel.applicant_id == applicant_id
        ).all()
        
        uploaded_tests = set()
        for doc in uploaded_docs:
            if doc.test_types:
                uploaded_tests.update(doc.test_types)
        
        # Create status report
        test_status = {}
        for test in required_tests:
            test_status[test] = {
                "uploaded": test in uploaded_tests,
                "document_id": None
            }
            if test in uploaded_tests:
                doc = next(
                    (d for d in uploaded_docs if test in (d.test_types or [])),
                    None
                )
                if doc:
                    test_status[test]["document_id"] = doc.id
        
        return {
            "package_id": package.id,
            "package_name": package.name,
            "required_tests": required_tests,
            "test_status": test_status,
            "all_uploaded": all(test in uploaded_tests for test in required_tests)
        }
    except Exception as e:
        logger.error(f"Error getting required tests: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail=f"Error getting required tests: {str(e)}"
        )

@router.get("/{document_id}", response_model=Document)
def get_document(document_id: int, db: Session = Depends(get_db)):
    """Get a document by ID"""
    document = document_service.get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document

@router.get("/applicant/{applicant_id}", response_model=List[Document])
def get_applicant_documents(applicant_id: int, db: Session = Depends(get_db)):
    """Get all documents for an applicant"""
    return document_service.get_applicant_documents(db, applicant_id)

@router.get("/category/{applicant_id}", response_model=List[Document])
def get_category_documents(
    applicant_id: int,
    test_types: List[str] = Query(
        ..., 
        description="List of test types to filter by",
        example=["CBC", "ECG"],
    ),
    db: Session = Depends(get_db)
):
    """Get all documents with any of the specified test types for an applicant"""
    # Validate test types against enum
    valid_test_types = set(t.value for t in TestType)
    invalid_types = [t for t in test_types if t.upper() not in valid_test_types]
    if invalid_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid test types: {', '.join(invalid_types)}. Valid types are: {', '.join(valid_test_types)}"
        )
    
    return document_service.get_category_documents(db, applicant_id, test_types)

@router.post("/{applicant_id}/analyze-folder", response_model=FolderAnalysis)
async def analyze_applicant_folder(
    applicant_id: int,
    db: Session = Depends(get_db)
):
    """Analyze all documents for an applicant"""
    return await ai_service.analyze_folder(db, applicant_id)

@router.post("/{document_id}/process-recommendations", response_model=RecommendationResponse)
async def process_doctor_recommendations(
    document_id: int,
    db: Session = Depends(get_db)
):
    """
    Process a document to extract text, generate patient info, and create doctor recommendations.
    
    This endpoint takes a document that has already been uploaded and processed for insights,
    and performs the following additional steps:
    1. Extracts text from the document
    2. Generates patient information
    3. Creates doctor recommendations based on the patient information
    
    The document must already exist in the system.
    """
    return await document_service.process_doctor_recommendations(db, document_id)

@router.get("/{document_id}/content")
async def get_document_content(
    document_id: int,
    db: Session = Depends(get_db)
):
    """Get the content of a document"""
    document = document_service.get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    if not os.path.exists(document.file_path):
        raise HTTPException(status_code=404, detail="Document file not found")
    
    # Return the file with appropriate content type
    return FileResponse(
        document.file_path,
        media_type=document.file_type,
        filename=document.file_name,
        content_disposition_type="inline"
    ) 