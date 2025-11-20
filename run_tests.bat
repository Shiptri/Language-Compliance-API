@echo off
REM Script to run tests on Windows

echo Running Language Compliance API Tests...
echo ========================================

REM Run tests with coverage
pytest tests/ -v --cov=app --cov-report=html --cov-report=term

echo.
echo Tests completed!
echo Coverage report generated in htmlcov\index.html

pause

