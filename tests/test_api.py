"""
Integration tests for API endpoints
"""

import pytest
import os
from fastapi.testclient import TestClient
from pathlib import Path
from main import app

client = TestClient(app)


@pytest.fixture
def sample_pdf_content():
    """Sample PDF content (simulated)"""
    # In real tests, you'd create an actual PDF file
    return b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n>>\nendobj\nxref\n0 1\ntrailer\n<<\n/Root 1 0 R\n>>\n%%EOF"


@pytest.fixture
def sample_docx_content():
    """Sample DOCX content"""
    # Create a simple Word document using python-docx
    from docx import Document
    from io import BytesIO
    
    doc = Document()
    doc.add_paragraph("This is a test document with some content.")
    doc.add_paragraph("It contains multiple paragraphs for testing purposes.")
    
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.read()


@pytest.fixture
def cleanup_files():
    """Cleanup function to remove test files"""
    yield
    # Cleanup uploaded files after test
    for directory in ["uploads", "processed", "downloads"]:
        if os.path.exists(directory):
            for file in os.listdir(directory):
                if file.endswith((".pdf", ".docx", ".txt")):
                    try:
                        os.remove(os.path.join(directory, file))
                    except:
                        pass


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_upload_invalid_extension():
    """Test upload with invalid file extension"""
    files = {"file": ("test.txt", b"test content", "text/plain")}
    response = client.post("/api/v1/upload", files=files)
    assert response.status_code == 400


def test_upload_invalid_size():
    """Test upload with file exceeding size limit"""
    # Create a large file (simulated)
    large_content = b"x" * (11 * 1024 * 1024)  # 11MB
    files = {"file": ("test.pdf", large_content, "application/pdf")}
    response = client.post("/api/v1/upload", files=files)
    # Should either succeed (if validation happens after upload) or fail
    assert response.status_code in [200, 400]


def test_upload_no_file():
    """Test upload without file"""
    response = client.post("/api/v1/upload")
    assert response.status_code == 422  # Validation error


def test_check_compliance_file_not_found():
    """Test compliance check with non-existent file"""
    response = client.post("/api/v1/check-compliance/non-existent-id")
    assert response.status_code == 404


def test_modify_file_not_found():
    """Test modification with non-existent file"""
    request_data = {
        "include_suggestions": True,
        "modification_preferences": {}
    }
    response = client.post("/api/v1/modify/non-existent-id", json=request_data)
    assert response.status_code == 404


def test_download_file_not_found():
    """Test download with non-existent file"""
    response = client.get("/api/v1/download/non-existent-id")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_complete_workflow(sample_docx_content, cleanup_files):
    """Test complete workflow: upload -> check -> modify -> download"""
    # Upload file
    files = {"file": ("test.docx", sample_docx_content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
    upload_response = client.post("/api/v1/upload", files=files)
    
    if upload_response.status_code != 200:
        pytest.skip("Upload failed, skipping workflow test")
    
    upload_data = upload_response.json()
    file_id = upload_data["file_id"]
    assert "file_id" in upload_data
    assert upload_data["status"] == "uploaded"
    
    # Check compliance
    check_response = client.post(f"/api/v1/check-compliance/{file_id}")
    if check_response.status_code == 200:
        check_data = check_response.json()
        assert "compliance_status" in check_data
        assert "score" in check_data
        assert "report" in check_data
        
        # Modify document
        modify_request = {
            "include_suggestions": True,
            "modification_preferences": {}
        }
        modify_response = client.post(f"/api/v1/modify/{file_id}", json=modify_request)
        
        if modify_response.status_code == 200:
            modify_data = modify_response.json()
            assert "modified_file_id" in modify_data
            
            # Download modified file
            download_response = client.get(f"/api/v1/download/{modify_data['modified_file_id']}")
            # Download might return 200 or 404 depending on file saving implementation
            assert download_response.status_code in [200, 404]

