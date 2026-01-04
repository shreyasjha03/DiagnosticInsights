"""
Service module for finding and recommending doctors.
"""
import os
import json
import logging
import shutil
from typing import Dict, Optional, List
from datetime import datetime
from app.modules.doctor_finder.crew import DoctorFinderCrew
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Set up logging
logger = logging.getLogger(__name__)

# Debug print for troubleshooting
print(f"SERPER_API_KEY: {'Found' if os.getenv('SERPER_API_KEY') else 'Not Found'}")
print(f"OPENAI_API_KEY: {'Found' if os.getenv('OPENAI_API_KEY') else 'Not Found'}")
print(f"Current working directory: {os.getcwd()}")

# Ensure SerperAI API key is set in the environment
if not os.getenv("SERPER_API_KEY"):
    logger.warning("SERPER_API_KEY not set in environment. Doctor recommendations may not work properly.")
else:
    logger.info("SERPER_API_KEY is set. Ready to search for doctors.")

class DoctorRecommendationService:
    """Service for finding and recommending doctors."""
    
    def __init__(self):
        """Initialize the service."""
        self.output_dir = os.path.join(os.getcwd(), "output", "doctor_recommendations")
        os.makedirs(self.output_dir, exist_ok=True)
    
    def process_doctor_search(self, patient_info: Dict) -> str:
        """
        Search for doctors based on patient info and save results.
        
        Args:
            patient_info: Dictionary containing patient information including:
                - location: The city or area to search for doctors
                - doctor_required: The type of doctor/specialist needed
                
        Returns:
            Path to the JSON file containing doctor recommendations
        
        Raises:
            ValueError: If required API keys are missing or if the search fails
        """
        try:
            # Check if OpenAI API key is available and valid
            openai_key = os.getenv("OPENAI_API_KEY", "")
            serper_key = os.getenv("SERPER_API_KEY", "")
            
            if not openai_key:
                logger.warning("OpenAI API key not set. Doctor recommendations may not work properly.")
                raise ValueError("OpenAI API key required for doctor recommendations")
                
            if not serper_key:
                logger.warning("Serper API key not set. Doctor recommendations may not work properly.")
                raise ValueError("Serper API key required for doctor search")
                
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
                # Create fallback JSON in case the crew fails
                fallback_data = self._create_fallback_recommendations(patient_info)
                
                # Initialize the crew
                crew = DoctorFinderCrew()
                
                # Basic validation
                if not hasattr(crew, 'crew') or not callable(crew.crew):
                    logger.error("❌ DoctorFinderCrew is missing the crew() method")
                    raise ValueError("CrewAI implementation error: crew() method missing")
                
                # Run the crew with proper inputs
                crew_instance = crew.crew()
                logger.info(f"Created crew instance successfully: {crew_instance}")
                
                # Start the crew
                crew_instance.kickoff(inputs=inputs)
                logger.info("Crew completed successfully")
                
            except Exception as e:
                # Check for quota exceeded errors
                error_message = str(e).lower()
                logger.error(f"Crew error: {error_message}")
                
                if "quota" in error_message or "rate limit" in error_message or "429" in error_message:
                    logger.error(f"OpenAI quota exceeded during doctor search: {str(e)}")
                    raise ValueError("OpenAI quota exceeded. Please try again later or upgrade your plan.")
                else:
                    # Re-raise the original exception
                    raise
            
            # Move doc_info.json to output directory
            source_path = 'doc_info.json'  # Default output from CrewAI
            if os.path.exists(source_path):
                # Generate a unique filename based on patient info
                base_filename = f"{patient_info['location']}_{patient_info['doctor_required']}".lower().replace(" ", "_")
                dest_path = os.path.join(self.output_dir, f"{base_filename}.json")
                shutil.move(source_path, dest_path)
                logger.info(f"✅ Doctor information saved to {dest_path}")
                return dest_path
            else:
                logger.error("❌ Doctor information file not found")
                logger.info("Using fallback recommendations")
                
                # Save fallback recommendations
                base_filename = f"{patient_info['location']}_{patient_info['doctor_required']}".lower().replace(" ", "_")
                dest_path = os.path.join(self.output_dir, f"{base_filename}.json")
                
                with open(dest_path, 'w', encoding='utf-8') as f:
                    json.dump(fallback_data, f, indent=2)
                
                return dest_path
                
        except ValueError as ve:
            # Handle known validation errors
            logger.error(f"❌ Doctor search validation error: {str(ve)}")
            raise
        except Exception as e:
            logger.error(f"❌ Doctor search failed: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            raise
    
    def get_doctor_recommendations(self, patient_info: Dict) -> Dict:
        """
        Get doctor recommendations based on patient info.
        
        Args:
            patient_info: Dictionary containing patient information
            
        Returns:
            Dictionary with doctor recommendations or error information
        """
        try:
            # Generate cache filename based on patient info
            cache_filename = f"{patient_info['location']}_{patient_info['doctor_required']}".lower().replace(" ", "_")
            cached_file_path = os.path.join(self.output_dir, f"{cache_filename}.json")
            
            # Check if we already have recommendations cached
            if os.path.exists(cached_file_path):
                logger.info(f"Using cached doctor recommendations from {cached_file_path}")
                try:
                    with open(cached_file_path, 'r') as f:
                        file_content = f.read()
                        
                    # Try parsing as JSON
                    try:
                        data = json.loads(file_content)
                    except json.JSONDecodeError:
                        # If it's not valid JSON, treat the content as a string
                        logger.warning(f"File {cached_file_path} contains invalid JSON, treating as text")
                        data = file_content
                        
                    # Standardize format to use recommendations key
                    return self._standardize_response_format(data)
                except Exception as e:
                    logger.error(f"Error reading cached recommendations: {str(e)}")
                    # If there's an error, continue with a new search
            
            # Process doctor search
            try:
                result_file = self.process_doctor_search(patient_info)
                
                # Load and return the doctor recommendations
                if os.path.exists(result_file):
                    try:
                        with open(result_file, 'r') as f:
                            file_content = f.read()
                            
                        # Try parsing as JSON
                        try:
                            data = json.loads(file_content)
                        except json.JSONDecodeError:
                            # If it's not valid JSON, treat the content as a string
                            logger.warning(f"File {result_file} contains invalid JSON, treating as text")
                            data = file_content
                            
                        # Standardize format to use recommendations key
                        return self._standardize_response_format(data)
                    except Exception as e:
                        logger.error(f"Error reading search results: {str(e)}")
                        return {"error": f"Failed to parse doctor recommendations: {str(e)}"}
                else:
                    return {"error": "Failed to generate doctor recommendations"}
                    
            except ValueError as ve:
                if "quota exceeded" in str(ve).lower():
                    # Create fallback recommendations when quota is exceeded
                    logger.warning("Creating fallback doctor recommendations due to OpenAI quota limitations")
                    fallback_recommendations = self._create_fallback_recommendations(patient_info)
                    
                    # Save fallback recommendations
                    with open(cached_file_path, 'w', encoding='utf-8') as f:
                        json.dump(fallback_recommendations, f, indent=2)
                    
                    return fallback_recommendations
                else:
                    # Re-raise other validation errors
                    raise
                
        except Exception as e:
            logger.error(f"Error getting doctor recommendations: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            return {"error": f"Error getting doctor recommendations: {str(e)}"}
    
    def _standardize_response_format(self, data: Dict) -> Dict:
        """
        Standardize the response format to make it consistent.
        
        Args:
            data: The doctor recommendations data
            
        Returns:
            Standardized data with a consistent format
        """
        try:
            # First check for malformed JSON string with JSON code block
            if isinstance(data, str):
                # Try to extract JSON block
                import re
                json_blocks = re.findall(r'```(?:json)?\s*\n(.*?)```', data, re.DOTALL)
                if json_blocks:
                    try:
                        extracted_data = json.loads(json_blocks[0])
                        if isinstance(extracted_data, list):
                            return {
                                "recommendations": extracted_data,
                                "system_note": "Doctor recommendations parsed from text."
                            }
                    except json.JSONDecodeError:
                        pass  # If JSON parsing fails, continue with other methods
            
            # Check if this is already using our standardized format
            if isinstance(data, dict) and "recommendations" in data:
                return data
                
            # Check if this is using the 'doctors' format from the LLM
            if isinstance(data, dict) and "doctors" in data:
                # Return in our standardized format
                return {
                    "recommendations": data["doctors"],
                    "system_note": "Doctor recommendations for your search criteria."
                }
                
            # For any other format, try to adapt it
            if isinstance(data, list):
                # If it's a list, assume it's a list of doctors
                return {
                    "recommendations": data,
                    "system_note": "Doctor recommendations for your search criteria."
                }
                
            # If we can't standardize, return as is with empty recommendations
            logger.warning(f"Unable to standardize doctor recommendation format: {data}")
            return {
                "recommendations": [],
                "system_note": "Could not process doctor recommendations properly.",
                "error": "Invalid data format received from search"
            }
        except Exception as e:
            logger.error(f"Error standardizing response: {str(e)}")
            return {
                "recommendations": [],
                "system_note": "Error processing doctor recommendations.",
                "error": f"Error processing doctor data: {str(e)}"
            }
    
    def _create_fallback_recommendations(self, patient_info: Dict) -> Dict:
        """
        Create fallback doctor recommendations when API quota is exceeded.
        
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
        
    def get_supported_specialties(self) -> List[str]:
        """
        Get a list of supported doctor specialties.
        
        Returns:
            List of supported doctor specialties
        """
        return [
            "Cardiologist",
            "Dermatologist",
            "Endocrinologist",
            "Gastroenterologist",
            "Neurologist",
            "Oncologist",
            "Ophthalmologist",
            "Orthopedist",
            "Pediatrician",
            "Psychiatrist",
            "Pulmonologist",
            "Rheumatologist",
            "Urologist"
        ]
    
    def fix_recommendation_files(self) -> Dict:
        """
        Fix malformed recommendation files in the output directory.
        
        Returns:
            Dictionary with count of fixed files
        """
        try:
            fixed_count = 0
            files = os.listdir(self.output_dir)
            
            for file in files:
                if not file.endswith('.json'):
                    continue
                    
                file_path = os.path.join(self.output_dir, file)
                try:
                    # Read the file
                    with open(file_path, 'r') as f:
                        file_content = f.read()
                    
                    # Try to parse as JSON first
                    try:
                        data = json.loads(file_content)
                        # If it's already valid JSON, check if it's in our standard format
                        if isinstance(data, dict) and "recommendations" in data:
                            continue  # Already in the correct format
                        
                        # If it has 'doctors' key, standardize it
                        if isinstance(data, dict) and "doctors" in data:
                            standardized = {
                                "recommendations": data["doctors"],
                                "system_note": "Doctor recommendations for your search criteria."
                            }
                            # Save the standardized format
                            with open(file_path, 'w', encoding='utf-8') as f:
                                json.dump(standardized, f, indent=2)
                            fixed_count += 1
                            continue
                    except json.JSONDecodeError:
                        # Not valid JSON, try to extract JSON from the text
                        import re
                        json_blocks = re.findall(r'```(?:json)?\s*\n(.*?)```', file_content, re.DOTALL)
                        if json_blocks:
                            try:
                                extracted_data = json.loads(json_blocks[0])
                                if isinstance(extracted_data, list):
                                    standardized = {
                                        "recommendations": extracted_data,
                                        "system_note": "Doctor recommendations parsed from text."
                                    }
                                    # Save the standardized format
                                    with open(file_path, 'w', encoding='utf-8') as f:
                                        json.dump(standardized, f, indent=2)
                                    fixed_count += 1
                                    continue
                            except json.JSONDecodeError:
                                pass
                except Exception as e:
                    logger.error(f"Error fixing recommendation file {file}: {str(e)}")
            
            return {"fixed_count": fixed_count}
        except Exception as e:
            logger.error(f"Error fixing recommendation files: {str(e)}")
            return {"error": f"Error fixing recommendation files: {str(e)}"} 