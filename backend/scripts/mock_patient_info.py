import os
import sys
import json
import asyncio
from datetime import datetime

# Add the parent directory to the Python path so we can import the app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

async def mock_patient_info_extraction(text_content, document_name):
    """
    A mock function that simulates the analyze_text_for_patient_info function
    but doesn't require API keys.
    """
    print(f"\nAnalyzing text for patient information: {document_name}")
    
    # Extract patient name
    patient_name = "Unknown Patient"
    if "Patient Name:" in text_content:
        lines = text_content.split("\n")
        for line in lines:
            if "Patient Name:" in line:
                patient_name = line.split("Patient Name:")[1].strip()
                break
    
    # Extract location
    location = "Unknown City"
    if "Location:" in text_content:
        lines = text_content.split("\n")
        for line in lines:
            if "Location:" in line:
                location = line.split("Location:")[1].strip()
                break
    
    # Extract diagnostic center
    center = "Unknown Center"
    if "Diagnostic Center:" in text_content:
        lines = text_content.split("\n")
        for line in lines:
            if "Diagnostic Center:" in line:
                center = line.split("Diagnostic Center:")[1].strip()
                break
    
    # Determine doctor type
    doctor_required = "general physician"
    if "Blood" in text_content or "CBC" in text_content:
        doctor_required = "hematologist"
    elif "skin" in text_content.lower() or "derma" in text_content.lower():
        doctor_required = "dermatologist"
    
    # Create the patient info JSON
    patient_info = {
        "patient_name": patient_name,
        "location": location,
        "center": center,
        "doctor_required": doctor_required
    }
    
    # Create the output directory if it doesn't exist
    script_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    output_dir = os.path.join(script_dir, "output", "patient_info")
    os.makedirs(output_dir, exist_ok=True)
    
    # Create the output file path
    safe_filename = document_name.replace('/', '_').replace('\\', '_')
    safe_filename = os.path.splitext(safe_filename)[0]  # Remove extension if any
    output_file_path = os.path.join(output_dir, f"{safe_filename}.json")
    
    # Save the patient info to a JSON file
    with open(output_file_path, "w", encoding="utf-8") as f:
        json.dump(patient_info, f, indent=2)
    
    print(f"Successfully saved patient info to: {output_file_path}")
    
    return patient_info

async def test_with_mock_function():
    """Test the mock patient info extraction function"""
    
    # Create a test file in the output/text directory
    test_content = """
    MEDICAL REPORT
    
    Patient Name: Jane Doe
    Age: 32
    Gender: Female
    Date: 2023-06-20
    Location: Boston
    
    Diagnostic Center: Boston Medical Center
    Referring Doctor: Dr. Robert Johnson
    
    TEST RESULTS:
    
    Complete Blood Count (CBC):
    - White Blood Cell Count: 7.2 x 10^9/L (Normal: 4.0-11.0)
    - Red Blood Cell Count: 4.8 x 10^12/L (Normal: 4.5-5.5)
    - Hemoglobin: 13.8 g/dL (Normal: 12.0-16.0)
    - Hematocrit: 41% (Normal: 36-46%)
    - Platelet Count: 280 x 10^9/L (Normal: 150-400)
    
    ASSESSMENT:
    All results are within normal range. No abnormalities detected.
    
    RECOMMENDATIONS:
    Routine follow-up in 12 months.
    """
    
    # Create the output/text directory if it doesn't exist
    script_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    text_dir = os.path.join(script_dir, "output", "text")
    os.makedirs(text_dir, exist_ok=True)
    
    # Save the test content to a file
    text_file_name = f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    text_file_path = os.path.join(text_dir, text_file_name)
    
    with open(text_file_path, "w", encoding="utf-8") as f:
        f.write(test_content)
    
    print(f"Created test medical report at: {text_file_path}")
    
    # Extract patient info from the test file
    result = await mock_patient_info_extraction(test_content, text_file_name)
    
    print(f"Extraction result: {result}")
    
    # Check if the JSON file was created
    script_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    output_dir = os.path.join(script_dir, "output", "patient_info")
    json_file_path = os.path.join(output_dir, f"{os.path.splitext(text_file_name)[0]}.json")
    
    if os.path.exists(json_file_path):
        print(f"JSON file created successfully at: {json_file_path}")
        # Read the file to verify content
        with open(json_file_path, 'r') as f:
            file_content = json.load(f)
            print(f"File content: {file_content}")
        
        # Verify expected values
        expected_values = {
            "patient_name": "Jane Doe",
            "location": "Boston",
            "center": "Boston Medical Center",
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
        print(f"ERROR: JSON file not created at {json_file_path}")

if __name__ == "__main__":
    asyncio.run(test_with_mock_function()) 