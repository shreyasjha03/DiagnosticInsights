import requests
import time
import sys

# Configuration
BASE_URL = "http://localhost:8085/api/v1"

def test_health():
    """Test the health check endpoint"""
    try:
        response = requests.get(f"{BASE_URL.split('/api/v1')[0]}/health")
        print(f"Health check status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Health check failed: {str(e)}")
        return False

def wait_for_api():
    """Wait for the API to be ready"""
    print("Waiting for API to be ready...")
    max_retries = 30
    for i in range(max_retries):
        if test_health():
            print("API is ready!")
            return True
        print(f"API not ready yet (attempt {i+1}/{max_retries}), waiting...")
        time.sleep(2)
    print("API failed to start after multiple attempts")
    return False

def create_test_applicant():
    """Create a test applicant"""
    print("\nCreating test applicant...")
    applicant_data = {
        "name": "Test User",
        "age": 50,
        "gender": "Male",
        "aadhaar_number": "123456789012",
        "adverse_medical_history": False
    }
    
    try:
        response = requests.post(f"{BASE_URL}/applicants/", json=applicant_data)
        print(f"Status: {response.status_code}")
        if response.status_code in [200, 201]:
            print(f"Applicant created with ID: {response.json()['id']}")
            return response.json()['id']
        else:
            print(f"Failed to create applicant: {response.text}")
            return None
    except Exception as e:
        print(f"Error creating applicant: {str(e)}")
        return None

if __name__ == "__main__":
    if wait_for_api():
        applicant_id = create_test_applicant()
        if applicant_id:
            print("\nQuick test passed! The API is working correctly.")
            sys.exit(0)
        else:
            print("\nTest failed: Could not create applicant.")
            sys.exit(1)
    else:
        print("\nTest failed: API is not responding.")
        sys.exit(1) 