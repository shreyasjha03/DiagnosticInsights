#!/usr/bin/env python
"""
Command-line tool for finding doctor recommendations.

Example usage:
    python scripts/doctor_recommendations/find_doctors.py --location "Mumbai" --specialty "Cardiologist"
"""
import os
import sys
import json
import argparse
import logging
from datetime import datetime

# Add the project root to the Python path
script_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, script_dir)

from app.modules.doctor_finder.service import DoctorRecommendationService

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

def setup_argparse():
    """Set up argument parser for command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Find doctor recommendations based on location and specialty."
    )
    
    parser.add_argument(
        "--location", 
        required=True, 
        help="City or area where to find doctors (e.g., 'Mumbai', 'Delhi')"
    )
    
    parser.add_argument(
        "--specialty", 
        required=True, 
        help="Medical specialty required (e.g., 'Cardiologist', 'Neurologist')"
    )
    
    parser.add_argument(
        "--force", 
        action="store_true", 
        help="Force a new search even if cached results exist"
    )
    
    return parser.parse_args()

def display_recommendations(doctor_info):
    """Display doctor recommendations in a readable format."""
    if "error" in doctor_info:
        print(f"\n❌ Error: {doctor_info['error']}")
        return
        
    if "system_note" in doctor_info:
        print(f"\nNote: {doctor_info['system_note']}")
        
    if "is_fallback" in doctor_info and doctor_info["is_fallback"]:
        print("\n⚠️ Using fallback recommendations due to API limitations.")
    
    print("\n=== RECOMMENDED DOCTORS ===")
    
    if "recommendations" not in doctor_info or not doctor_info["recommendations"]:
        print("\nNo doctor recommendations found.")
        return
        
    for i, doctor in enumerate(doctor_info["recommendations"], 1):
        print(f"\n--- Doctor {i} ---")
        print(f"Name: {doctor.get('Full_Name', 'N/A')}")
        
        experience = doctor.get('Years_of_Experience', 'N/A')
        if experience != 'N/A' and experience > 0:
            print(f"Experience: {experience} years")
        
        fees = doctor.get('Consultation_Fees', 'N/A')
        if fees != 'N/A' and fees > 0:
            print(f"Consultation Fees: ₹{fees}")
            
        print(f"Hospital/Clinic: {doctor.get('Hospital_or_Clinic_Name', 'N/A')}")
        print(f"Address: {doctor.get('Hospital_or_Clinic_Address', 'N/A')}")

def main():
    """Main function to run the doctor recommendation search."""
    args = setup_argparse()
    
    # Initialize the doctor recommendation service
    service = DoctorRecommendationService()
    
    # Check if the specialty is supported
    supported_specialties = service.get_supported_specialties()
    normalized_specialty = args.specialty.strip().title()
    
    if normalized_specialty not in supported_specialties:
        print(f"\n⚠️ Warning: '{normalized_specialty}' might not be a standard specialty.")
        print(f"Supported specialties include: {', '.join(supported_specialties)}")
        proceed = input("\nDo you want to proceed with this specialty? (y/n): ")
        if proceed.lower() != 'y':
            print("Exiting...")
            return
    
    # Set up patient info
    patient_info = {
        'location': args.location.strip(),
        'doctor_required': normalized_specialty
    }
    
    print(f"\nSearching for {normalized_specialty} in {args.location}...")
    
    try:
        # Check if we need to force a new search
        if args.force:
            # Delete any existing cached file
            cache_filename = f"{patient_info['location']}_{patient_info['doctor_required']}".lower().replace(" ", "_")
            cached_file_path = os.path.join(service.output_dir, f"{cache_filename}.json")
            if os.path.exists(cached_file_path):
                os.remove(cached_file_path)
                print("Removed cached results. Performing new search...")
        
        # Get doctor recommendations
        doctor_info = service.get_doctor_recommendations(patient_info)
        
        # Display the results
        display_recommendations(doctor_info)
        
    except Exception as e:
        logger.error(f"Error in doctor recommendation process: {str(e)}")
        print(f"\n❌ Error: {str(e)}")

if __name__ == "__main__":
    main() 