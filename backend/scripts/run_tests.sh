#!/bin/bash

# Make sure the application is running
echo "Checking if the application is running..."
if ! docker-compose ps | grep -q "app.*Up"; then
    echo "Starting the application..."
    docker-compose up -d
    echo "Waiting for the application to start..."
    sleep 10
fi

# Create test files directory if it doesn't exist
mkdir -p tests/test_files

# Run the tests
echo "Running tests..."
python tests/test_api.py

echo "Tests completed!" 