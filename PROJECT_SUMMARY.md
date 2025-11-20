# Language Compliance API - Project Summary

## Overview

This project implements a comprehensive AI-powered Language Compliance API using FastAPI. The system processes PDF and Word documents, checks them against English writing guidelines, and provides AI-powered modifications for improved compliance.

## Key Features Implemented

### ✅ API Development
- **FastAPI Framework**: Modern, async-ready API framework
- **File Upload Endpoint**: Secure handling of PDF and Word document uploads
- **File Validation**: Extension and size validation with proper error handling
- **RESTful Design**: Well-structured API endpoints following REST principles

### ✅ Document Processing
- **PDF Parser**: Extracts text from PDF documents using PyPDF2
- **Word Parser**: Extracts text from .docx files using python-docx
- **Metadata Extraction**: Captures document metadata (title, author, pages, etc.)
- **Section Identification**: Basic document structure analysis

### ✅ AI Agent Implementation
- **OpenAI Integration**: Uses GPT-4 for compliance checking and document modification
- **Fallback Mode**: Basic compliance checking when OpenAI API is unavailable
- **Comprehensive Analysis**: Checks for:
  - Grammar issues
  - Clarity problems
  - Sentence structure
  - Punctuation errors
  - Spelling mistakes
  - Consistency issues
  - Style violations

### ✅ Compliance Reporting
- **Detailed Reports**: Structured JSON reports with categorized issues
- **Severity Levels**: Critical, high, medium, low severity classifications
- **Suggestions**: AI-generated suggestions for each issue
- **Compliance Score**: 0-100 score indicating overall compliance

### ✅ Document Modification
- **AI-Powered Editing**: Request AI to modify documents for better compliance
- **Preference Support**: Customizable modification preferences
- **Download Functionality**: Download modified documents

### ✅ Security & Validation
- **File Type Validation**: Only allows PDF and Word documents
- **Size Limits**: Configurable maximum file size (default 10MB)
- **Secure Storage**: Organized file storage with UUID-based naming
- **Input Sanitization**: Proper handling of user inputs

### ✅ Testing
- **Unit Tests**: Tests for parsers, validators, and AI agent
- **Integration Tests**: End-to-end API workflow tests
- **Test Coverage**: Comprehensive test suite with pytest
- **CI/CD Ready**: Test configuration for continuous integration

## Project Structure

```
LanguageComplianceAPIusingPythonFastAPI/
├── app/
│   ├── __init__.py
│   ├── config.py              # Configuration and settings
│   ├── models.py              # Pydantic models for validation
│   ├── routers/
│   │   ├── __init__.py
│   │   └── compliance.py      # API route handlers
│   ├── services/
│   │   ├── __init__.py
│   │   ├── file_handler.py    # File upload/download handling
│   │   ├── document_parser.py # PDF/Word parsing
│   │   └── ai_agent.py        # AI compliance checking
│   └── utils/
│       ├── __init__.py
│       └── validators.py      # File validation utilities
├── tests/
│   ├── __init__.py
│   ├── test_api.py            # API integration tests
│   ├── test_parsers.py        # Parser unit tests
│   ├── test_ai_agent.py       # AI agent tests
│   └── test_validators.py     # Validator tests
├── main.py                    # FastAPI application entry point
├── requirements.txt           # Python dependencies
├── pytest.ini                 # Pytest configuration
├── README.md                  # Comprehensive documentation
├── start_server.bat           # Windows startup script
├── start_server.sh            # Linux/Mac startup script
├── run_tests.bat              # Windows test runner
└── run_tests.sh               # Linux/Mac test runner
```

## API Endpoints

### 1. `POST /api/v1/upload`
Upload a PDF or Word document for compliance checking.

**Request**: Multipart form data with file
**Response**: `UploadResponse` with file_id

### 2. `POST /api/v1/check-compliance/{file_id}`
Check document compliance against English guidelines.

**Response**: `ComplianceCheckResponse` with detailed report

### 3. `POST /api/v1/modify/{file_id}`
Request AI to modify document for better compliance.

**Request**: `ModificationRequest` with preferences
**Response**: `ModificationResponse` with modified file ID

### 4. `GET /api/v1/download/{file_id}`
Download original or modified document.

**Response**: File download

### 5. `GET /api/v1/health`
Health check endpoint.

**Response**: System status and configuration info

## Technology Stack

- **Framework**: FastAPI 0.104.1
- **Python**: 3.8+ (async/await support)
- **AI/ML**: OpenAI GPT-4 API
- **PDF Processing**: PyPDF2 3.0.1
- **Word Processing**: python-docx 1.1.0
- **Validation**: Pydantic 2.5.0
- **Testing**: pytest 7.4.3
- **File Handling**: aiofiles 23.2.1

## Configuration

The application uses environment variables for configuration:

- `OPENAI_API_KEY`: Your OpenAI API key (required for full AI features)
- `API_HOST`: Server host (default: 0.0.0.0)
- `API_PORT`: Server port (default: 8000)
- `MAX_UPLOAD_SIZE`: Maximum file size in bytes (default: 10MB)
- `ALLOWED_EXTENSIONS`: Comma-separated list (default: pdf,docx)

## Usage Example

```python
import requests

# 1. Upload document
with open("document.pdf", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/v1/upload",
        files={"file": f}
    )
file_id = response.json()["file_id"]

# 2. Check compliance
response = requests.post(
    f"http://localhost:8000/api/v1/check-compliance/{file_id}"
)
report = response.json()
print(f"Compliance Score: {report['score']}/100")
print(f"Issues Found: {report['total_issues']}")

# 3. Request modification
response = requests.post(
    f"http://localhost:8000/api/v1/modify/{file_id}",
    json={"include_suggestions": True}
)
modified_file_id = response.json()["modified_file_id"]

# 4. Download modified document
response = requests.get(
    f"http://localhost:8000/api/v1/download/{modified_file_id}"
)
with open("document_modified.txt", "wb") as f:
    f.write(response.content)
```

## Testing

Run the test suite:
```bash
pytest tests/ -v --cov=app --cov-report=html
```

Test coverage includes:
- File upload validation
- Document parsing (PDF and Word)
- Compliance checking (with and without OpenAI)
- Document modification
- Error handling
- API workflow integration

## Performance Considerations

- **Async Operations**: All file I/O operations are async
- **Efficient Parsing**: Optimized document parsing for large files
- **Caching**: Processed documents are cached for faster access
- **Batch Processing**: Can handle multiple documents concurrently

## Security Features

- File type validation
- File size limits
- Secure file storage with UUIDs
- Input sanitization
- Error handling without exposing internals
- CORS configuration for API access

## Future Enhancements

Potential improvements for production deployment:

1. **Database Integration**: Store compliance reports and file metadata
2. **User Authentication**: Add JWT-based authentication
3. **Rate Limiting**: Implement API rate limiting
4. **Queue System**: Use Celery for async document processing
5. **Document Conversion**: Convert modified text back to PDF/Word format
6. **Multi-language Support**: Extend to other languages
7. **Advanced NLP**: Integrate additional NLP libraries (spaCy, LanguageTool)
8. **Monitoring**: Add logging and monitoring (Prometheus, Grafana)
9. **Docker**: Containerize the application
10. **API Versioning**: Implement proper API versioning strategy

## Compliance Guidelines

The system checks documents against these English writing guidelines:

1. **Grammar**: Subject-verb agreement, verb tenses, articles
2. **Sentence Structure**: Clear, concise sentences, avoid run-ons
3. **Clarity**: Clear and specific language, avoid ambiguity
4. **Punctuation**: Proper use of punctuation marks
5. **Spelling**: Check for spelling errors and typos
6. **Consistency**: Consistent terminology and style
7. **Active Voice**: Prefer active over passive voice
8. **Word Choice**: Appropriate vocabulary for audience

## License

This project is created for assessment purposes only.

---

**Status**: ✅ Complete and Ready for Testing
**Last Updated**: 2024
**Version**: 1.0.0

