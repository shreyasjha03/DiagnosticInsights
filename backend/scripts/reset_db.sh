#!/bin/bash

echo "Restarting containers..."
docker-compose down
docker-compose up -d

echo "Done! The database has been reset." 