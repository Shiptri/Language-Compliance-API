#!/bin/bash
# Script to run tests

echo "Running Language Compliance API Tests..."
echo "========================================"

# Run tests with coverage
pytest tests/ -v --cov=app --cov-report=html --cov-report=term

echo ""
echo "Tests completed!"
echo "Coverage report generated in htmlcov/index.html"

