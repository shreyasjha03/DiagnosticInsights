import os
import requests
import json
import time
from pathlib import Path

# Configuration
BASE_URL = "http://localhost:8085/api/v1"
TEST_FILES_DIR = Path(__file__).parent / "test_files"

# Ensure test files directory exists
os.makedirs(TEST_FILES_DIR, exist_ok=True)

# Create a sample PDF file for testing if it doesn't exist
sample_pdf_path = TEST_FILES_DIR / "sample_medical_report.pdf"
if not sample_pdf_path.exists():
    with open(sample_pdf_path, "w") as f:
        f.write("This is a sample medical report content for testing purposes.\n")
        f.write("Patient shows normal vital signs.\n")
        f.write("Blood pressure: 120/80 mmHg\n")
        f.write("Heart rate: 72 bpm\n")
        f.write("No abnormalities detected.")

# Create a sample image file for testing if it doesn't exist
sample_image_path = TEST_FILES_DIR / "sample_xray.jpg"
if not sample_image_path.exists():
    with open(sample_image_path, "w") as f:
        f.write("This is a placeholder for a sample X-ray image file.\n")
        f.write("In a real scenario, this would be a binary image file.")

def test_health_check():
    """Test the health check endpoint"""
    print("\n=== Testing Health Check ===")
    response = requests.get(f"{BASE_URL.split('/api/v1')[0]}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    print("✅ Health check test passed")

def test_create_applicant():
    """Test creating a new applicant"""
    print("\n=== Testing Applicant Creation ===")
    applicant_data = {
        "name": "John Doe",
        "age": 50,
        "gender": "Male",
        "aadhaar_number": "123456789012",
        "adverse_medical_history": False
    }
    
    response = requests.post(f"{BASE_URL}/applicants/", json=applicant_data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    assert response.status_code in [200, 201]
    assert response.json()["name"] == applicant_data["name"]
    assert response.json()["age"] == applicant_data["age"]
    
    # Store the applicant ID for later tests
    applicant_id = response.json()["id"]
    print(f"✅ Applicant creation test passed (ID: {applicant_id})")
    return applicant_id

def test_get_applicant(applicant_id):
    """Test retrieving an applicant by ID"""
    print("\n=== Testing Get Applicant ===")
    response = requests.get(f"{BASE_URL}/applicants/{applicant_id}")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    assert response.status_code == 200
    assert response.json()["id"] == applicant_id
    print("✅ Get applicant test passed")

def test_update_applicant(applicant_id):
    """Test updating an applicant"""
    print("\n=== Testing Update Applicant ===")
    update_data = {
        "name": "John Smith",
        "adverse_medical_history": True
    }
    
    response = requests.put(f"{BASE_URL}/applicants/{applicant_id}", json=update_data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    assert response.status_code == 200
    assert response.json()["name"] == update_data["name"]
    assert response.json()["adverse_medical_history"] == update_data["adverse_medical_history"]
    print("✅ Update applicant test passed")

def test_upload_document(applicant_id):
    """Test uploading a document for an applicant"""
    print("\n=== Testing Document Upload ===")
    
    # Prepare the file for upload
    files = {"file": open(sample_pdf_path, "rb")}
    data = {"applicant_id": applicant_id, "folder_name": "medical_reports"}
    
    response = requests.post(f"{BASE_URL}/documents/upload", files=files, data=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    assert response.status_code in [200, 201]
    assert response.json()["applicant_id"] == applicant_id
    
    # Store the document ID for later tests
    document_id = response.json()["id"]
    print(f"✅ Document upload test passed (ID: {document_id})")
    return document_id

def test_upload_multiple_documents(applicant_id):
    """Test uploading multiple documents for an applicant"""
    print("\n=== Testing Multiple Document Upload ===")
    
    # Prepare the files for upload
    files = [
        ("files", open(sample_pdf_path, "rb")),
        ("files", open(sample_image_path, "rb"))
    ]
    data = {"applicant_id": applicant_id, "folder_name": "medical_reports"}
    
    response = requests.post(f"{BASE_URL}/documents/upload-multiple", files=files, data=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    assert response.status_code in [200, 201]
    assert len(response.json()) == 2  # Should return 2 documents
    print("✅ Multiple document upload test passed")

def test_get_document(document_id):
    """Test retrieving a document by ID"""
    print("\n=== Testing Get Document ===")
    response = requests.get(f"{BASE_URL}/documents/{document_id}")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    assert response.status_code == 200
    assert response.json()["id"] == document_id
    print("✅ Get document test passed")

def test_get_applicant_documents(applicant_id):
    """Test retrieving all documents for an applicant"""
    print("\n=== Testing Get Applicant Documents ===")
    response = requests.get(f"{BASE_URL}/documents/applicant/{applicant_id}")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    assert response.status_code == 200
    assert len(response.json()) >= 1  # Should have at least one document
    print("✅ Get applicant documents test passed")

def test_get_folder_documents(applicant_id):
    """Test retrieving all documents in a folder for an applicant"""
    print("\n=== Testing Get Folder Documents ===")
    folder_name = "medical_reports"
    response = requests.get(f"{BASE_URL}/documents/folder/{applicant_id}/{folder_name}")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    assert response.status_code == 200
    assert len(response.json()) >= 1  # Should have at least one document
    print("✅ Get folder documents test passed")

def run_all_tests():
    """Run all tests in sequence"""
    try:
        # Wait for the API to be ready
        max_retries = 30
        retry_interval = 2
        for i in range(max_retries):
            try:
                requests.get(f"{BASE_URL.split('/api/v1')[0]}/health")
                print("API is ready!")
                break
            except requests.exceptions.ConnectionError:
                print(f"API not ready yet (attempt {i+1}/{max_retries}), waiting...")
                time.sleep(retry_interval)
        
        # Run the tests
        test_health_check()
        applicant_id = test_create_applicant()
        test_get_applicant(applicant_id)
        test_update_applicant(applicant_id)
        document_id = test_upload_document(applicant_id)
        test_upload_multiple_documents(applicant_id)
        test_get_document(document_id)
        test_get_applicant_documents(applicant_id)
        test_get_folder_documents(applicant_id)
        
        print("\n🎉 All tests passed successfully!")
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        raise

if __name__ == "__main__":
    run_all_tests() 