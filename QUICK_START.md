# Quick Start Guide

## Prerequisites

- Python 3.8 or higher
- pip package manager
- OpenAI API key (optional but recommended)

## Installation (3 steps)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Create .env File
Create a `.env` file in the project root:
```
OPENAI_API_KEY=your_api_key_here
```

### 3. Start the Server
```bash
# Windows
start_server.bat

# Linux/Mac
./start_server.sh

# Or directly
uvicorn main:app --reload
```

## Test the API

1. Open browser: `http://localhost:8000/docs`
2. Try the `/api/v1/health` endpoint
3. Upload a PDF or Word document using `/api/v1/upload`

## Quick Test with cURL

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Upload document
curl -X POST "http://localhost:8000/api/v1/upload" \
  -F "file=@your_document.pdf"

# Check compliance (replace {file_id} with actual ID from upload)
curl -X POST "http://localhost:8000/api/v1/check-compliance/{file_id}"
```

## Run Tests

```bash
# Windows
run_tests.bat

# Linux/Mac
./run_tests.sh

# Or directly
pytest tests/ -v
```

## API Endpoints Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/upload` | Upload document |
| POST | `/api/v1/check-compliance/{file_id}` | Check compliance |
| POST | `/api/v1/modify/{file_id}` | Request modification |
| GET | `/api/v1/download/{file_id}` | Download document |

## Troubleshooting

**Issue**: OpenAI API key not working
- **Solution**: System works in fallback mode without API key (basic compliance checking)

**Issue**: Import errors
- **Solution**: Ensure virtual environment is activated and dependencies installed

**Issue**: Port already in use
- **Solution**: Change `API_PORT` in `.env` file or kill the process using port 8000

**Issue**: File upload fails
- **Solution**: Check file size (max 10MB) and extension (.pdf or .docx only)

## Next Steps

1. Read the full [README.md](README.md) for detailed documentation
2. Check [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) for architecture overview
3. Review test files in `tests/` directory for usage examples
4. Explore API documentation at `http://localhost:8000/docs`

