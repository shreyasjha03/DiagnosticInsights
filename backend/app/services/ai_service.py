from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from langchain_community.chat_models import ChatOllama
from langchain_core.messages import HumanMessage
from langchain_community.document_loaders import PyPDFLoader, UnstructuredImageLoader
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional, Set, Literal
from enum import Enum
from pydantic import BaseModel, Field
from app.models.document import Document
from app.models.ai_prompt import AIPrompt
from app.core.config import settings
from datetime import datetime
import io
import os
import logging
import pathlib
from app.models.applicant import Applicant
from app.models.folder_analysis import FolderAnalysis
import json
from dotenv import load_dotenv
from app.services.doctor_service import get_doctor_recommendations

# Load environment variables from .env file
load_dotenv()

# Set up logging
logger = logging.getLogger(__name__)

# Define model types
ModelType = Literal["gemini", "openai", "llama"]

# Get model selection from environment or default to gemini
_model_from_env = os.getenv("DEFAULT_MODEL", "gemini")
# Validate the model type
if _model_from_env not in ["gemini", "openai", "llama"]:
    logger.warning(f"Invalid model type '{_model_from_env}' specified in DEFAULT_MODEL. Falling back to 'gemini'.")
    DEFAULT_MODEL: ModelType = "gemini"
else:
    DEFAULT_MODEL: ModelType = _model_from_env
logger.info(f"Using AI model: {DEFAULT_MODEL}")

# Get API keys directly from environment variables
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
LLAMA_API_KEY = os.getenv("LLAMA_API_KEY", "")

# Debug: Print API keys (mask most of the key for security)
print(f"GEMINI_API_KEY: {GEMINI_API_KEY[:5]}...{GEMINI_API_KEY[-5:] if GEMINI_API_KEY else 'Not set'}")
print(f"OPENAI_API_KEY: {OPENAI_API_KEY[:5]}...{OPENAI_API_KEY[-5:] if OPENAI_API_KEY else 'Not set'}")
print(f"LLAMA_API_KEY: {LLAMA_API_KEY[:5]}...{LLAMA_API_KEY[-5:] if LLAMA_API_KEY else 'Not set'}")

def get_llm(model_type: ModelType = DEFAULT_MODEL):
    """Get the appropriate LLM based on model type"""
    if model_type == "gemini":
        return ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=GEMINI_API_KEY,
            temperature=0.1
        )
    elif model_type == "openai":
        return ChatOpenAI(
            model_name="gpt-4o",
            openai_api_key=OPENAI_API_KEY,
            temperature=0.1
        )
    elif model_type == "llama":
        # Use Llama API instead of local model
        return ChatOllama(
            model="llama3",
            api_key=LLAMA_API_KEY,
            temperature=0.1
        )
    else:
        raise ValueError(f"Unsupported model type: {model_type}")

class TestType(str, Enum):
    MER = "MER"
    URINE_ROUTINE = "URINE_ROUTINE"  # Includes RUA, CUE
    FBS = "FBS"
    HBA1C = "HBA1C"
    CHOLESTEROL = "CHOLESTEROL"
    GGT = "GGT"
    CREATININE = "CREATININE"
    SGOT = "SGOT"
    SGPT = "SGPT"
    HDL = "HDL"
    ECG = "ECG"
    CBC = "CBC"  # Complete Blood Count
    CBC_ESR = "CBC_ESR"  # CBC with ESR
    BILIRUBIN = "BILIRUBIN"
    HBSAG = "HBSAG"
    HIV = "HIV"
    HCV = "HCV"  # ANTI HCV ANTIBODY
    TMT = "TMT"
    ECHO_2D = "ECHO_2D"
    PFT = "PFT"  # PULMONARY FUNCTION TEST
    USG_ABDOMEN = "USG_ABDOMEN"
    CEA = "CEA"
    HOMOCYSTEINE = "HOMOCYSTEINE"
    PAP_SMEAR = "PAP_SMEAR"
    PSA = "PSA"
    LIPID_PROFILE = "LIPID_PROFILE"
    LIVER_FUNCTION = "LIVER_FUNCTION"
    RENAL_FUNCTION = "RENAL_FUNCTION"
    CHEST_XRAY = "CHEST_XRAY"
    OTHER = "OTHER"

class TableRow(BaseModel):
    parameter: str = Field(description="Name of the parameter measured")
    value: str = Field(description="Measured value")
    unit: str = Field(description="Unit of measurement")
    normal_range: str = Field(description="Normal range for this parameter")
    is_within_range: bool = Field(description="Whether the value is within normal range")
    test_type: TestType = Field(description="The specific test this parameter belongs to")

class Form(BaseModel):
    test_types: List[TestType] = Field(description="List of tests identified in the document")
    summary: str = Field(description="Document Summary")
    abnormalities: str = Field(description="Abnormalities in the document")
    risk_factors: str = Field(description="Underwriting Risks")
    table_data: Optional[List[TableRow]] = Field(None, description="Extracted tabular data with range analysis, if available")

class FolderAnalysisResult(BaseModel):
    underwriter_comments: str = Field(description="Detailed analysis of the medical findings and their implications")
    risk_assessment: str = Field(description="Overall risk evaluation based on completed tests and findings")
    recommendation: str = Field(description="Clear next steps and recommendation for application processing")

def get_prompt_template(db: Session, prompt_name: str) -> str:
    """Get a prompt template from the database"""
    prompt = db.query(AIPrompt).filter(AIPrompt.name == prompt_name).first()
    if not prompt:
        # Fallback to default prompts if not found in DB
        default_prompts = {
            "document_analysis": """Analyze the following medical document and provide:
1. Identify all medical tests present in the document. Map any variations to these standard test types:
   - MER (Medical Examination Report)
   - URINE_ROUTINE (includes RUA, CUE, Urine Analysis)
   - FBS (Fasting Blood Sugar)
   - HBA1C (Glycated Hemoglobin)
   - CHOLESTEROL (Total Cholesterol)
   - GGT (Gamma-Glutamyl Transferase)
   - CREATININE (Serum/Ser. Creatinine)
   - SGOT
   - SGPT
   - HDL
   - ECG (Electrocardiogram)
   - CBC (Complete Blood Count)
   - CBC_ESR (CBC with ESR)
   - BILIRUBIN (Total Bilirubin)
   - HBSAG (Hepatitis B Surface Antigen)
   - HIV
   - HCV (Anti HCV Antibody)
   - TMT (Treadmill Test)
   - ECHO_2D (2D Echocardiography)
   - PFT (Pulmonary Function Test)
   - USG_ABDOMEN (USG Whole Abdomen/USG abdomen)
   - CEA
   - HOMOCYSTEINE (Serum Homocysteine)
   - PAP_SMEAR
   - PSA (Prostate Specific Antigen)
   - LIPID_PROFILE
   - LIVER_FUNCTION (Liver Function Test)
   - RENAL_FUNCTION (Renal/Kidney Function Test)
   - CHEST_XRAY

2. A summary of the findings
3. Any abnormalities detected
4. Risk factors for underwriting
5. For each test that contains tabular data:
   - Extract all measured parameters
   - Include their values, units, and normal ranges
   - Determine if each value is within the normal range""",
            "folder_analysis": """You are an experienced medical underwriter. Based on the medical documents analysis, provide underwriting insights.

Medical Test Mapping:
When analyzing required vs completed tests, use these standard test names:
MER, URINE_ROUTINE (includes RUA/CUE), FBS, HBA1C, CHOLESTEROL, GGT, CREATININE, SGOT, SGPT, HDL, ECG, CBC, CBC_ESR, BILIRUBIN, HBSAG, HIV, HCV, TMT, ECHO_2D, PFT, USG_ABDOMEN, CEA, HOMOCYSTEINE, PAP_SMEAR, PSA, LIPID_PROFILE, LIVER_FUNCTION, RENAL_FUNCTION, CHEST_XRAY

Note: 
- "Liver function test" includes SGOT, SGPT, GGT, and BILIRUBIN
- "Urine Routine Analysis/RUA/CUE" should be mapped to URINE_ROUTINE
- "USG Whole Abdomen/USG abdomen" should be mapped to USG_ABDOMEN
- "CBC with ESR" should be mapped to CBC_ESR

Applicant Profile:
- Age: {age}
- Gender: {gender}
- Adverse Medical History: {adverse_medical_history}

Medical Test Status:
- Required Tests: {required_tests}
- Completed Tests: {completed_tests}

Document Findings:
- Abnormalities: {abnormalities}
- Risk Factors: {risk_factors}
- Test Summaries: {summaries}

Provide your analysis in exactly three sections marked with === like this:

===UNDERWRITER_COMMENTS===
[Your detailed analysis of the medical findings, their implications, and any concerns]

===RISK_ASSESSMENT===
[Your evaluation of the overall risk level based on completed tests and findings]

===RECOMMENDATION===
[Your clear next steps and recommendation for application processing]"""
        }
        return default_prompts.get(prompt_name, "")
    
    return prompt.prompt_text

def load_document(file_path: str):
    """Load document content based on file type"""
    file_extension = file_path.lower().split('.')[-1]
    
    if file_extension == 'pdf':
        loader = PyPDFLoader(file_path)
        return loader.load()
    elif file_extension in ['jpg', 'jpeg', 'png']:
        loader = UnstructuredImageLoader(file_path)
        return loader.load()
    else:
        raise ValueError(f"Unsupported file type: {file_extension}")

def extract_structured_data(db: Session, file_path: str, model_type: ModelType = DEFAULT_MODEL):
    """Extract structured data from a document using LangChain"""
    print(f"\nProcessing document: {file_path}")
    
    try:
        # Load document content
        docs = load_document(file_path)
        document_content = "\n".join([doc.page_content for doc in docs])
        
        # Note: We no longer save the text here, as it's done in analyze_document
        # to ensure we use the original filename from the database record
        
        # Get prompt from database
        prompt_text = get_prompt_template(db, "document_analysis")
        print("Retrieved prompt template")
        
        # Create parser
        parser = PydanticOutputParser(pydantic_object=Form)
        
        # Create prompt
        prompt = PromptTemplate(
            template=prompt_text + "\n\n{format_instructions}\n\nDocument content:\n{document_content}",
            input_variables=["document_content"],
            partial_variables={"format_instructions": parser.get_format_instructions()}
        )
        
        # Format prompt with document content
        formatted_prompt = prompt.format(document_content=document_content)
        
        # Get LLM
        llm = get_llm(model_type)
        print(f"Using model: {model_type}")
        
        # Generate response
        print("Sending request to LLM...")
        start_time = datetime.now()
        
        # Different handling based on model type
        if model_type in ["gemini", "openai", "llama"]:
            response = llm.invoke([HumanMessage(content=formatted_prompt)])
            response_text = response.content
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        print(f"Received response in {processing_time:.2f} seconds")
        
        # Parse response
        try:
            result = parser.parse(response_text)
        except Exception as e:
            print(f"Error parsing response: {str(e)}")
            print(f"Raw response: {response_text}")
            # Create a minimal result with error information
            result = Form(
                test_types=[TestType.OTHER],
                summary=f"Error parsing document: {str(e)}",
                abnormalities="Unable to extract abnormalities due to parsing error",
                risk_factors="Unable to extract risk factors due to parsing error",
                table_data=[]
            )
        
        # Estimate token usage (rough approximation)
        input_tokens = len(formatted_prompt.split()) * 1.3  # Rough estimate
        output_tokens = len(response_text.split()) * 1.3    # Rough estimate
        total_tokens = input_tokens + output_tokens
        
        token_info = {
            'model_id': model_type,
            'total_tokens': int(total_tokens),
            'input_tokens': int(input_tokens),
            'output_tokens': int(output_tokens),
            'processing_time': processing_time
        }
        
        print("Analysis completed successfully")
        return result, token_info
    
    except Exception as e:
        print(f"Error in extract_structured_data: {str(e)}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        
        # Return minimal result with error information
        result = Form(
            test_types=[TestType.OTHER],
            summary=f"Error processing document: {str(e)}",
            abnormalities="Unable to process document",
            risk_factors="Unable to process document",
            table_data=[]
        )
        
        token_info = {
            'model_id': model_type,
            'total_tokens': 0,
            'input_tokens': 0,
            'output_tokens': 0,
            'processing_time': 0
        }
        
        return result, token_info

# Function to choose model based on task
def get_model_for_task(task: str) -> ModelType:
    """
    Choose the appropriate model based on the task.
    Document analysis, patient info extraction, and folder analysis use Gemini.
    Doctor recommendation related tasks use OpenAI.
    """
    # For document analysis tasks, always use Gemini
    if task in ["document_analysis", "patient_info", "folder_analysis"]:
        return "gemini"
    # For other tasks, use default model (which could be configured differently)
    return DEFAULT_MODEL

async def analyze_document(db: Session, document: Document, model_type: ModelType = None) -> Dict[str, Any]:
    """Analyze a single document using LangChain"""
    # Use Gemini for document analysis
    if model_type is None:
        model_type = get_model_for_task("document_analysis")
        
    try:
        print(f"\nAnalyzing document ID: {document.id} with model: {model_type}")
        
        # First extract and save the text with the original filename
        extracted_text = None
        output_file_path = None
        try:
            print(f"Loading document from: {document.file_path}")
            docs = load_document(document.file_path)
            document_content = "\n".join([doc.page_content for doc in docs])
            extracted_text = document_content  # Store the extracted text for later use if needed
            print(f"Extracted {len(document_content)} characters of text")
            
            # Create output directory if it doesn't exist
            # Use absolute path
            script_dir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            output_dir = os.path.join(script_dir, "output", "text")
            print(f"Using output directory: {output_dir}")
            os.makedirs(output_dir, exist_ok=True)
            
            # Use the original document name from database record
            # Remove any problematic characters from filename
            safe_filename = document.file_name.replace('/', '_').replace('\\', '_')
            safe_filename = os.path.splitext(safe_filename)[0]  # Remove extension
            output_file_path = os.path.join(output_dir, f"{safe_filename}.txt")
            print(f"Will save text to: {output_file_path}")
            
            # Save the extracted text
            with open(output_file_path, "w", encoding="utf-8") as f:
                f.write(document_content)
            print(f"Successfully saved extracted text to: {output_file_path}")
            
            # Test if file was actually created
            if os.path.exists(output_file_path):
                file_size = os.path.getsize(output_file_path)
                print(f"Verified file exists with size: {file_size} bytes")
            else:
                print(f"WARNING: File was not created at {output_file_path}")
                
        except Exception as e:
            print(f"Error saving extracted text: {str(e)}")
            import traceback
            print(traceback.format_exc())
        
        # Note: Patient info and doctor recommendation processing has been moved to a separate function
        
        # Now continue with normal analysis
        result, token_info = extract_structured_data(db, document.file_path, model_type)
        
        # Update document with analysis results and token usage
        document.summary = result.summary
        document.abnormalities = result.abnormalities
        document.risk_factors = result.risk_factors
        document.test_types = [test.value for test in result.test_types]
        
        # If there's table data, process it
        if result.table_data:
            # Convert TableRow objects to dictionaries and organize by test type
            table_data_dict = {}
            for row in result.table_data:
                test_type = row.test_type.value
                if test_type not in table_data_dict:
                    table_data_dict[test_type] = []
                
                # Use model_dump() instead of dict() to avoid deprecation warnings
                table_data_dict[test_type].append({
                    "parameter": row.parameter,
                    "value": row.value,
                    "unit": row.unit,
                    "normal_range": row.normal_range,
                    "is_within_range": row.is_within_range
                })
            
            document.table_data = table_data_dict
        
        # Save the changes
        db.commit()
        
        # Return the result as a dictionary
        return {
            "test_types": [test.value for test in result.test_types],
            "summary": result.summary,
            "abnormalities": result.abnormalities,
            "risk_factors": result.risk_factors,
            "table_data": document.table_data,
            "token_info": token_info
        }
        
    except Exception as e:
        print(f"Error during document analysis: {str(e)}")
        import traceback
        print(traceback.format_exc())
        return {}

async def analyze_folder(db: Session, applicant_id: int, model_type: ModelType = None) -> Dict[str, Any]:
    """Analyze all documents for an applicant and provide underwriter insights"""
    # Use Gemini for folder analysis
    if model_type is None:
        model_type = get_model_for_task("folder_analysis")
        
    print(f"\nAnalyzing folder for applicant {applicant_id} with model: {model_type}")
    
    # Get the applicant and their selected package
    applicant = db.query(Applicant).filter(Applicant.id == applicant_id).first()
    if not applicant or not applicant.selected_package:
        return {
            "missing_tests": [],
            "completed_tests": [],
            "underwriter_comments": "No package selected for applicant",
            "risk_assessment": "Cannot assess without package selection",
            "recommendation": "Pending package selection"
        }
    
    # Initialize token usage tracking
    token_info = {
        'model_id': model_type,
        'total_tokens': 0,
        'input_tokens': 0,
        'output_tokens': 0
    }
    
    # Check for adverse medical history
    if applicant.adverse_medical_history:
        result = {
            "missing_tests": [],
            "completed_tests": [],
            "underwriter_comments": "Applicant has adverse medical history. Manual underwriting required.",
            "risk_assessment": "High Risk - Adverse Medical History",
            "recommendation": "Refer to Senior Underwriter for detailed assessment"
        }
        
        # Create or update folder analysis with adverse history flag
        folder_analysis = db.query(FolderAnalysis).filter(
            FolderAnalysis.applicant_id == applicant_id
        ).first()
        
        if not folder_analysis:
            folder_analysis = FolderAnalysis(applicant_id=applicant_id)
            db.add(folder_analysis)
        
        folder_analysis.has_adverse_history = True
        folder_analysis.missing_tests = result["missing_tests"]
        folder_analysis.completed_tests = result["completed_tests"]
        folder_analysis.underwriter_comments = result["underwriter_comments"]
        folder_analysis.risk_assessment = result["risk_assessment"]
        folder_analysis.recommendation = result["recommendation"]
        
        # Update token usage information
        folder_analysis.model_id = token_info['model_id']
        folder_analysis.total_tokens = token_info['total_tokens']
        folder_analysis.input_tokens = token_info['input_tokens']
        folder_analysis.output_tokens = token_info['output_tokens']
        
        db.commit()
        return result
    
    # Get all documents for the applicant
    documents = db.query(Document).filter(Document.applicant_id == applicant_id).all()
    print(f"Found {len(documents)} documents to analyze")
    
    # Get required tests from the selected package
    required_tests = {test.upper() for test in applicant.selected_package.medical_tests.get("test_name", [])}
    print(f"Required tests from package: {required_tests}")
    
    # Collect all completed tests and their findings
    completed_tests = set()
    abnormalities = []
    risk_factors = []
    summaries = []
    
    for doc in documents:
        if doc.test_types:
            completed_tests.update(test.upper() for test in doc.test_types)
        if doc.abnormalities:
            abnormalities.append(doc.abnormalities)
        if doc.risk_factors:
            risk_factors.append(doc.risk_factors)
        if doc.summary:
            summaries.append(doc.summary)
        
        # Aggregate token usage from document analysis
        if doc.total_tokens:
            token_info['total_tokens'] += doc.total_tokens
        if doc.input_tokens:
            token_info['input_tokens'] += doc.input_tokens
        if doc.output_tokens:
            token_info['output_tokens'] += doc.output_tokens
    
    # Calculate missing tests
    missing_tests = list(required_tests - completed_tests)
    completed_tests = list(completed_tests)
    
    print(f"Completed tests: {completed_tests}")
    print(f"Missing tests: {missing_tests}")
    
    # Generate underwriter insights using LangChain
    try:
        # Get the folder analysis prompt from the database
        prompt_text = get_prompt_template(db, "folder_analysis")
        
        # Format the prompt with applicant and test information
        formatted_prompt = prompt_text.format(
            age=applicant.age,
            gender=applicant.gender,
            adverse_medical_history=False,  # We know it's False at this point
            required_tests=", ".join(required_tests),
            completed_tests=", ".join(completed_tests),
            abnormalities=" | ".join(filter(None, abnormalities)),
            risk_factors=" | ".join(filter(None, risk_factors)),
            summaries=" | ".join(filter(None, summaries))
        )
        
        print(f"Sending formatted prompt to LLM")
        
        # Create parser for structured output
        parser = PydanticOutputParser(pydantic_object=FolderAnalysisResult)
        
        # Add format instructions to prompt
        formatted_prompt_with_instructions = (
            formatted_prompt + 
            "\n\nPlease provide your response in the following format:\n" +
            parser.get_format_instructions()
        )
        
        # Get LLM
        llm = get_llm(model_type)
        
        # Generate response
        start_time = datetime.now()
        
        # Different handling based on model type
        response = llm.invoke([HumanMessage(content=formatted_prompt_with_instructions)])
        response_text = response.content
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        # Update token usage with folder analysis
        input_tokens = len(formatted_prompt_with_instructions.split()) * 1.3  # Rough estimate
        output_tokens = len(response_text.split()) * 1.3    # Rough estimate
        token_info['total_tokens'] += int(input_tokens + output_tokens)
        token_info['input_tokens'] += int(input_tokens)
        token_info['output_tokens'] += int(output_tokens)
        
        # Parse the response to extract sections
        print(f"Parsing LLM response")
        
        # Try to parse structured output first
        try:
            parsed_result = parser.parse(response_text)
            underwriter_comments = parsed_result.underwriter_comments
            risk_assessment = parsed_result.risk_assessment
            recommendation = parsed_result.recommendation
        except Exception as e:
            print(f"Error parsing structured output: {str(e)}, falling back to marker extraction")
            # Fall back to marker extraction
            sections = {}
            for section in ['UNDERWRITER_COMMENTS', 'RISK_ASSESSMENT', 'RECOMMENDATION']:
                start_marker = f"==={section}==="
                end_marker = "==="
                
                start_idx = response_text.find(start_marker)
                if start_idx != -1:
                    start_idx += len(start_marker)
                    end_idx = response_text.find(end_marker, start_idx)
                    if end_idx == -1:  # If no end marker, take until the end
                        content = response_text[start_idx:].strip()
                    else:
                        content = response_text[start_idx:end_idx].strip()
                    sections[section] = content
            
            underwriter_comments = sections.get('UNDERWRITER_COMMENTS', 'Analysis pending')
            risk_assessment = sections.get('RISK_ASSESSMENT', 'Assessment pending')
            recommendation = sections.get('RECOMMENDATION', 'Recommendation pending')
        
    except Exception as e:
        print(f"Error generating underwriter insights: {str(e)}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        underwriter_comments = "Error analyzing documents"
        risk_assessment = "Unable to assess risk"
        recommendation = "Manual review required"
    
    # Update or create folder analysis
    folder_analysis = db.query(FolderAnalysis).filter(
        FolderAnalysis.applicant_id == applicant_id
    ).first()
    
    if not folder_analysis:
        folder_analysis = FolderAnalysis(applicant_id=applicant_id)
        db.add(folder_analysis)
    
    folder_analysis.has_adverse_history = False  # We know it's False at this point
    folder_analysis.missing_tests = missing_tests
    folder_analysis.completed_tests = completed_tests
    folder_analysis.underwriter_comments = underwriter_comments
    folder_analysis.risk_assessment = risk_assessment
    folder_analysis.recommendation = recommendation
    
    # Update token usage information
    folder_analysis.model_id = token_info['model_id']
    folder_analysis.total_tokens = token_info['total_tokens']
    folder_analysis.input_tokens = token_info['input_tokens']
    folder_analysis.output_tokens = token_info['output_tokens']
    
    db.commit()
    
    return {
        "missing_tests": missing_tests,
        "completed_tests": completed_tests,
        "underwriter_comments": underwriter_comments,
        "risk_assessment": risk_assessment,
        "recommendation": recommendation,
        "token_usage": token_info
    }

async def analyze_text_for_patient_info(text_content: str, document_name: str, model_type: ModelType = None) -> Dict[str, str]:
    """
    Analyze the extracted text to identify patient information and save to JSON file.
    """
    # Use Gemini for patient info extraction
    if model_type is None:
        model_type = get_model_for_task("patient_info")
        
    try:
        print(f"\nAnalyzing text for patient information: {document_name} with model: {model_type}")
        
        # Create the prompt for patient information extraction
        prompt = (
            "You are a medical data extraction assistant. Your task is to extract specific information from the medical report "
            "and format it as a JSON object. Be precise and only return the JSON object, nothing else.\n\n"
            "From this medical report, extract:\n"
            "1. Patient's full name (if not found, use 'Unknown Patient')\n"
            "2. City name (if not found, use 'Unknown City')\n"
            "3. Diagnostic center name (if not found, use 'Unknown Center')\n"
            "4. For doctor recommendation:\n"
            "   - If blood test related, use 'hematologist'\n"
            "   - If skin related, use 'dermatologist'\n"
            "   - If heart/cardiac related (ECG, ECHO, TMT), use 'cardiologist'\n"
            "   - If digestive system/liver related, use 'gastroenterologist'\n"
            "   - If diabetes/blood sugar related, use 'diabetologist'\n"
            "   - If hormone/endocrine related, use 'endocrinologist'\n"
            "   - If unclear, use 'general physician'\n\n"
            "Return EXACTLY in this format:\n"
            '{"patient_name": "value", "location": "value", "center": "value", "doctor_required": "value"}\n\n'
            f"Medical Report Text:\n{text_content}"
        )
        
        # Use the default model for analysis (not hardcoded to gemini)
        llm = get_llm(model_type)
        print(f"Using model: {model_type} for patient info extraction")
        
        # Generate response
        print("Sending request to LLM for patient info extraction...")
        start_time = datetime.now()
        
        response = llm.invoke([HumanMessage(content=prompt)])
        response_text = response.content
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        print(f"Received patient info in {processing_time:.2f} seconds")
        
        # Extract JSON from response
        try:
            # Clean up response to ensure it's valid JSON
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                raise ValueError("No JSON object found in response")
                
            json_text = response_text[json_start:json_end]
            patient_info = json.loads(json_text)
            
            # Ensure all required fields are present
            required_fields = ["patient_name", "location", "center", "doctor_required"]
            for field in required_fields:
                if field not in patient_info:
                    patient_info[field] = "Unknown"
            
            print(f"Extracted patient info: {patient_info}")
            
            # Create output directory if it doesn't exist
            script_dir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            output_dir = os.path.join(script_dir, "output", "patient_info")
            os.makedirs(output_dir, exist_ok=True)
            
            # Use the document name for the JSON file
            safe_filename = document_name.replace('/', '_').replace('\\', '_')
            safe_filename = os.path.splitext(safe_filename)[0]  # Remove extension if any
            output_file_path = os.path.join(output_dir, f"{safe_filename}.json")
            
            # Save the patient info to JSON file
            with open(output_file_path, "w", encoding="utf-8") as f:
                json.dump(patient_info, f, indent=2)
                
            print(f"Successfully saved patient info to: {output_file_path}")
            
            # Get doctor recommendations based on patient info
            try:
                print("Getting doctor recommendations...")
                doctor_recommendations = await get_doctor_recommendations(output_file_path)
                print(f"Doctor recommendations: {doctor_recommendations}")
            except Exception as e:
                print(f"Error getting doctor recommendations: {str(e)}")
                import traceback
                print(traceback.format_exc())
            
            return patient_info
            
        except Exception as e:
            print(f"Error parsing patient info response: {str(e)}")
            print(f"Raw response: {response_text}")
            
            # Create default patient info
            default_info = {
                "patient_name": "Unknown Patient",
                "location": "Unknown City",
                "center": "Unknown Center",
                "doctor_required": "general physician"
            }
            
            # Still try to save default info to JSON
            script_dir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            output_dir = os.path.join(script_dir, "output", "patient_info")
            os.makedirs(output_dir, exist_ok=True)
            
            safe_filename = document_name.replace('/', '_').replace('\\', '_')
            safe_filename = os.path.splitext(safe_filename)[0]
            output_file_path = os.path.join(output_dir, f"{safe_filename}.json")
            
            with open(output_file_path, "w", encoding="utf-8") as f:
                json.dump(default_info, f, indent=2)
                
            print(f"Saved default patient info to: {output_file_path}")
            
            return default_info
            
    except Exception as e:
        print(f"Error in analyze_text_for_patient_info: {str(e)}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        
        # Return default patient info on error
        return {
            "patient_name": "Unknown Patient",
            "location": "Unknown City",
            "center": "Unknown Center",
            "doctor_required": "general physician"
        } 