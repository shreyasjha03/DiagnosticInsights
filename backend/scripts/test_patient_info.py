import asyncio
import os
import sys
import json

# Add the parent directory to the Python path so we can import the app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.ai_service import analyze_text_for_patient_info

async def test_patient_info_extraction():
    """Test the patient info extraction feature"""
    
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
    
    print("Testing patient info extraction...")
    
    # Call the function with explicit model type
    result = await analyze_text_for_patient_info(test_data, document_name, model_type="openai")
    
    print(f"Extraction result: {result}")
    
    # Check if the file was created
    script_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    output_dir = os.path.join(script_dir, "output", "patient_info")
    output_file_path = os.path.join(output_dir, f"{os.path.splitext(document_name)[0]}.json")
    
    if os.path.exists(output_file_path):
        print(f"JSON file created successfully at: {output_file_path}")
        # Read the file to verify content
        with open(output_file_path, 'r') as f:
            file_content = json.load(f)
            print(f"File content: {file_content}")
        
        # Verify expected values
        expected_values = {
            "patient_name": "John Smith",
            "location": "New York City",
            "center": "NYC Medical Lab",
            "doctor_required": "hematologist"  # Should detect blood test
        }
        
        for key, expected_value in expected_values.items():
            if key in file_content:
                if file_content[key] == expected_value:
                    print(f"✓ {key} correctly extracted as '{expected_value}'")
                else:
                    print(f"✗ {key} extracted as '{file_content[key]}', expected '{expected_value}'")
            else:
                print(f"✗ {key} not found in the extracted data")
    else:
        print(f"ERROR: JSON file not created at {output_file_path}")

if __name__ == "__main__":
    asyncio.run(test_patient_info_extraction()) 