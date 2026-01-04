import asyncio
import os
import sys
import json
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add the parent directory to the Python path so we can import the app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.ai_service import analyze_text_for_patient_info

async def test_patient_info_extraction():
    """Test the patient info extraction feature using environment variables"""
    
    # Test data
    test_data = """
    MEDICAL REPORT
    
    Patient Name: John Smith
    Age: 45
    Gender: Male
    Date: 2023-05-15
    Location: New York City
    
    Diagnostic Center: NYC Medical Lab
    Referring Doctor: Dr. Jane Wilson
    
    TEST RESULTS:
    
    Complete Blood Count (CBC):
    - White Blood Cell Count: 8.5 x 10^9/L (Normal: 4.0-11.0)
    - Red Blood Cell Count: 5.1 x 10^12/L (Normal: 4.5-5.5)
    - Hemoglobin: 14.2 g/dL (Normal: 13.5-17.5)
    - Hematocrit: 42% (Normal: 41-50%)
    - Platelet Count: 250 x 10^9/L (Normal: 150-400)
    
    ASSESSMENT:
    The patient's blood work is within normal ranges. No significant abnormalities detected.
    
    RECOMMENDATIONS:
    Follow-up in 6 months for routine check-up.
    """
    
    # Document name for the output file
    document_name = "test_patient_report.pdf"
    
    # Print environment variables (masked for security)
    gemini_key = os.getenv("GEMINI_API_KEY", "")
    openai_key = os.getenv("OPENAI_API_KEY", "")
    print(f"GEMINI_API_KEY: {'*****' if gemini_key else 'Not set'}")
    print(f"OPENAI_API_KEY: {'*****' if openai_key else 'Not set'}")
    
    # Test both models if keys are available
    if gemini_key:
        print("\n=== Testing with Gemini model ===")
        result_gemini = await analyze_text_for_patient_info(test_data, "test_gemini_report.pdf", model_type="gemini")
        print(f"Gemini extraction result: {result_gemini}")
    
    if openai_key:
        print("\n=== Testing with OpenAI model ===")
        result_openai = await analyze_text_for_patient_info(test_data, "test_openai_report.pdf", model_type="openai")
        print(f"OpenAI extraction result: {result_openai}")
    
    if not gemini_key and not openai_key:
        print("No API keys found. Please set GEMINI_API_KEY or OPENAI_API_KEY in your .env file.")
        return
    
    # Check if files were created
    script_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    output_dir = os.path.join(script_dir, "output", "patient_info")
    
    print("\n=== Checking for output files ===")
    if os.path.exists(output_dir):
        files = os.listdir(output_dir)
        print(f"Files in {output_dir}:")
        for file in files:
            if file.endswith('.json'):
                file_path = os.path.join(output_dir, file)
                print(f"- {file} ({os.path.getsize(file_path)} bytes)")
                # Read and print file contents
                with open(file_path, 'r') as f:
                    file_content = json.load(f)
                    print(f"  Content: {file_content}")
    else:
        print(f"Output directory {output_dir} does not exist!")

if __name__ == "__main__":
    asyncio.run(test_patient_info_extraction()) 