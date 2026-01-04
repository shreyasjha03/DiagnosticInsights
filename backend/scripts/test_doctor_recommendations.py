import os
import sys
import json
import asyncio
from datetime import datetime

# Add the parent directory to the Python path so we can import the app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.doctor_service import get_doctor_recommendations

async def test_doctor_recommendations():
    """Test the doctor recommendation feature."""
    
    # Create a test patient info file
    test_patient_info = {
        "patient_name": "John Smith",
        "location": "New York City",
        "center": "NYC Medical Center",
        "doctor_required": "hematologist"
    }
    
    # Create the output/patient_info directory if it doesn't exist
    script_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    patient_info_dir = os.path.join(script_dir, "output", "patient_info")
    os.makedirs(patient_info_dir, exist_ok=True)
    
    # Save the test patient info to a file
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    patient_info_file = os.path.join(patient_info_dir, f"test_patient_{timestamp}.json")
    
    with open(patient_info_file, "w", encoding="utf-8") as f:
        json.dump(test_patient_info, f, indent=2)
    
    print(f"Created test patient info file: {patient_info_file}")
    
    # Get doctor recommendations
    try:
        print("\nGetting doctor recommendations...")
        doctor_recommendations = await get_doctor_recommendations(patient_info_file)
        print(f"\nDoctor recommendations: {json.dumps(doctor_recommendations, indent=2)}")
        
        # Check if recommendations were generated
        if "error" in doctor_recommendations:
            print(f"\n❌ Error: {doctor_recommendations['error']}")
        else:
            print("\n✅ Doctor recommendations generated successfully!")
            
            # Check the doctor_recommendations directory
            doctor_rec_dir = os.path.join(script_dir, "output", "doctor_recommendations")
            
            if os.path.exists(doctor_rec_dir):
                files = os.listdir(doctor_rec_dir)
                print(f"\nFiles in {doctor_rec_dir}:")
                for file in files:
                    if file.endswith('.json'):
                        file_path = os.path.join(doctor_rec_dir, file)
                        print(f"- {file} ({os.path.getsize(file_path)} bytes)")
    
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        print(traceback.format_exc())

if __name__ == "__main__":
    asyncio.run(test_doctor_recommendations()) 