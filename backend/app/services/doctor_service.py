import os
import json
import logging
import shutil
from typing import Dict
from datetime import datetime
from app.crew import FindDocCrew
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Set up logging
logger = logging.getLogger(__name__)

# Ensure SerperAI API key is set in the environment
if not os.getenv("SERPER_API_KEY"):
    logger.warning("SERPER_API_KEY not set in environment. Doctor recommendations may not work properly.")
else:
    logger.info("SERPER_API_KEY is set. Ready to search for doctors.")

def process_doctor_search(output_dir: str, patient_info: Dict) -> None:
    """Search for doctors based on patient info and save results."""
    try:
        # Check if OpenAI API key is available and valid
        openai_key = os.getenv("OPENAI_API_KEY", "")
        if not openai_key:
            logger.warning("OpenAI API key not set. Doctor recommendations may not work properly.")
            raise ValueError("OpenAI API key required for doctor recommendations")
            
        # Initialize crew with patient info
        inputs = {
            'location': patient_info['location'],
            'doctor_specialization': patient_info['doctor_required'],
            'current_year': str(datetime.now().year),
            'current_date': datetime.now().strftime('%Y-%m-%d')
        }
        
        logger.info(f"Starting doctor search for {patient_info['doctor_required']} in {patient_info['location']}")
        
        # Run crew and save output
        try:
            crew = FindDocCrew()
            crew.crew().kickoff(inputs=inputs)
        except Exception as e:
            # Check for quota exceeded errors
            error_message = str(e).lower()
            if "quota" in error_message or "rate limit" in error_message or "429" in error_message:
                logger.error(f"OpenAI quota exceeded during doctor search: {str(e)}")
                raise ValueError("OpenAI quota exceeded. Please try again later or upgrade your plan.")
            else:
                # Re-raise the original exception
                raise
        
        # Move doc_info.json to output directory
        source_path = 'doc_info.json'  # Default output from CrewAI
        if os.path.exists(source_path):
            dest_path = os.path.join(output_dir, 'doc_info.json')
            shutil.move(source_path, dest_path)
            logger.info(f"✅ Doctor information saved to {dest_path}")
        else:
            logger.error("❌ Doctor information file not found")
            
    except ValueError as ve:
        # Handle known validation errors
        logger.error(f"❌ Doctor search validation error: {str(ve)}")
        raise
    except Exception as e:
        logger.error(f"❌ Doctor search failed: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        raise

async def get_doctor_recommendations(patient_info_file: str) -> Dict:
    """
    Get doctor recommendations based on patient info stored in a JSON file.
    
    Args:
        patient_info_file: Path to the patient info JSON file
        
    Returns:
        Dictionary with doctor recommendations or error information
    """
    try:
        # Create output directory for doctor recommendations
        script_dir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        output_dir = os.path.join(script_dir, "output", "doctor_recommendations")
        os.makedirs(output_dir, exist_ok=True)
        
        # Load patient info from file
        with open(patient_info_file, 'r') as f:
            patient_info = json.load(f)
        
        # Generate file name for doctor recommendations
        base_filename = os.path.basename(patient_info_file)
        name_without_ext = os.path.splitext(base_filename)[0]
        doctor_info_file = os.path.join(output_dir, f"{name_without_ext}_doctors.json")
        
        # Check if we already have recommendations for this patient
        if os.path.exists(doctor_info_file):
            logger.info(f"Using existing doctor recommendations from {doctor_info_file}")
            with open(doctor_info_file, 'r') as f:
                return json.load(f)
        
        # Process doctor search
        try:
            process_doctor_search(output_dir, patient_info)
        except ValueError as ve:
            if "quota exceeded" in str(ve).lower():
                # Create fallback recommendations when quota is exceeded
                logger.warning("Creating fallback doctor recommendations due to OpenAI quota limitations")
                fallback_recommendations = create_fallback_recommendations(patient_info)
                
                # Save fallback recommendations
                with open(doctor_info_file, 'w', encoding='utf-8') as f:
                    json.dump(fallback_recommendations, f, indent=2)
                
                return fallback_recommendations
            else:
                # Re-raise other validation errors
                raise
        
        # Rename the output file to match our naming convention
        crew_output_path = os.path.join(output_dir, 'doc_info.json')
        if os.path.exists(crew_output_path):
            os.rename(crew_output_path, doctor_info_file)
        
        # Load and return the doctor recommendations
        if os.path.exists(doctor_info_file):
            with open(doctor_info_file, 'r') as f:
                return json.load(f)
        else:
            return {"error": "Failed to generate doctor recommendations"}
            
    except Exception as e:
        logger.error(f"Error getting doctor recommendations: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return {"error": f"Error getting doctor recommendations: {str(e)}"}

def create_fallback_recommendations(patient_info: Dict) -> Dict:
    """
    Create fallback doctor recommendations when OpenAI API quota is exceeded.
    
    Args:
        patient_info: Dictionary containing patient information
        
    Returns:
        Dictionary with generic doctor recommendations
    """
    doctor_type = patient_info.get('doctor_required', 'general physician')
    location = patient_info.get('location', 'Unknown City')
    
    # Create a fallback recommendation with a note about API limitations
    fallback_data = {
        "recommendations": [
            {
                "Full_Name": f"Dr. [Contact Hospital for {doctor_type.title()} Referrals]",
                "Years_of_Experience": 0,
                "Consultation_Fees": 0,
                "Hospital_or_Clinic_Name": "Local Medical Center",
                "Hospital_or_Clinic_Address": f"Please contact local hospitals in {location} for referrals"
            }
        ],
        "system_note": "Due to high demand, automated doctor search is temporarily unavailable. Please contact your local hospital for referrals.",
        "is_fallback": True
    }
    
    return fallback_data 