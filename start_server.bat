@echo off
REM Script to start the FastAPI server on Windows

echo Starting Language Compliance API Server...
echo ===========================================

REM Check if .env exists
if not exist .env (
    echo WARNING: .env file not found!
    echo Please create .env file with your OPENAI_API_KEY
    echo You can copy the format from README.md
    echo.
    pause
)

REM Start the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000

