#!/bin/bash
# Script to start the FastAPI server

echo "Starting Language Compliance API Server..."
echo "==========================================="

# Check if .env exists
if [ ! -f .env ]; then
    echo "WARNING: .env file not found!"
    echo "Please create .env file with your OPENAI_API_KEY"
    echo "You can copy the format from README.md"
    echo ""
    read -p "Press Enter to continue anyway..."
fi

# Start the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000

