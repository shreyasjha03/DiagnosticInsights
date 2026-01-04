import subprocess
import time
import os
import sys

def check_if_app_running():
    """Check if the Docker Compose services are running"""
    try:
        result = subprocess.run(
            ["docker-compose", "ps"],
            check=True,
            capture_output=True,
            text=True
        )
        return "app" in result.stdout and "Up" in result.stdout
    except subprocess.CalledProcessError:
        return False

def start_app():
    """Start the Docker Compose services"""
    print("Starting the application...")
    subprocess.run(["docker-compose", "up", "-d"], check=True)
    print("Waiting for the application to start...")
    time.sleep(10)

def run_tests():
    """Run the API tests"""
    print("Running tests...")
    
    # Create test files directory if it doesn't exist
    os.makedirs("tests/test_files", exist_ok=True)
    
    # Run the quick test first
    try:
        subprocess.run([sys.executable, "tests/quick_test.py"], check=True)
        print("Quick test passed, running full test suite...")
        # Run the full test suite
        subprocess.run([sys.executable, "tests/test_api.py"], check=True)
        print("All tests completed successfully!")
    except subprocess.CalledProcessError:
        print("Tests failed!")
        sys.exit(1)

if __name__ == "__main__":
    if not check_if_app_running():
        start_app()
    run_tests() 