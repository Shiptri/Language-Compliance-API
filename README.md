# Language Compliance API using Python FastAPI

An AI-powered system that processes document files (PDF or Word) and checks compliance against English guidelines. The system allows users to upload documents, receive compliance reports, and request AI-powered modifications to improve compliance.

## Features

- **Document Upload**: Accept PDF and Word (.docx) document uploads via REST API
- **AI-Powered Compliance Checking**: Assess documents against English writing guidelines
- **Detailed Reports**: Get comprehensive compliance reports with violations and suggestions
- **Auto-Correction**: Request AI to modify documents for better compliance
- **Secure File Handling**: Validated file uploads with size limits and format checking
- **Comprehensive Testing**: Unit and integration tests included

## Tech Stack

- **Framework**: FastAPI
- **AI/ML**: OpenAI GPT models for compliance checking
- **Document Processing**: PyPDF2, python-docx
- **Testing**: pytest, pytest-asyncio

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd LanguageComplianceAPIusingPythonFastAPI
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
   Create a `.env` file in the root directory with the following content:
   ```
   # OpenAI API Configuration
   OPENAI_API_KEY=your_openai_api_key_here
   
   # API Configuration (optional, defaults shown)
   API_HOST=0.0.0.0
   API_PORT=8000
   
   # File Upload Configuration (optional)
   MAX_UPLOAD_SIZE=10485760
   ALLOWED_EXTENSIONS=pdf,docx
   ```
   
   **Note**: Replace `your_openai_api_key_here` with your actual OpenAI API key.
   The system will work in fallback mode without the API key, but AI-powered features will be limited.

5. Create necessary directories:
```bash
mkdir -p uploads processed downloads
```

## Usage

### Start the API Server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### API Endpoints

#### 1. Upload Document for Compliance Check
```
POST /api/v1/upload
Content-Type: multipart/form-data

Body:
- file: (binary) PDF or Word document
```

**Response:**
```json
{
  "file_id": "uuid",
  "filename": "document.pdf",
  "status": "uploaded",
  "message": "File uploaded successfully"
}
```

#### 2. Check Document Compliance
```
POST /api/v1/check-compliance/{file_id}
```

**Response:**
```json
{
  "file_id": "uuid",
  "compliance_status": "non-compliant",
  "score": 75,
  "total_issues": 5,
  "report": {
    "grammar_issues": [...],
    "clarity_issues": [...],
    "structure_issues": [...],
    "recommendations": [...]
  }
}
```

#### 3. Request Document Modification
```
POST /api/v1/modify/{file_id}
Body:
{
  "include_suggestions": true,
  "modification_preferences": {}
}
```

**Response:**
```json
{
  "file_id": "uuid",
  "modified_file_id": "uuid",
  "status": "completed",
  "message": "Document modified successfully"
}
```

#### 4. Download Modified Document
```
GET /api/v1/download/{file_id}
```

## Testing

Run the test suite:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=. --cov-report=html
```

## Project Structure

```
.
├── main.py                 # FastAPI application entry point
├── app/
│   ├── __init__.py
│   ├── config.py          # Configuration settings
│   ├── models.py          # Pydantic models
│   ├── routers/           # API route handlers
│   │   ├── __init__.py
│   │   └── compliance.py
│   ├── services/          # Business logic
│   │   ├── __init__.py
│   │   ├── file_handler.py
│   │   ├── document_parser.py
│   │   └── ai_agent.py
│   └── utils/             # Utility functions
│       ├── __init__.py
│       └── validators.py
├── tests/                 # Test files
│   ├── __init__.py
│   ├── test_api.py
│   ├── test_parsers.py
│   └── test_ai_agent.py
├── uploads/              # Uploaded files
├── processed/            # Processed documents
├── downloads/            # Modified documents for download
├── requirements.txt
├── .env.example
└── README.md
```

## Security Considerations

- File size limits enforced
- File type validation
- Secure file storage
- Input sanitization
- Error handling without exposing internal details

## Performance Optimization

- Async file operations
- Efficient document parsing
- Optimized AI API calls
- Temporary file cleanup

## License

This project is created for assessment purpose Only.

