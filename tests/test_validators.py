"""
Unit tests for validators
"""

import pytest
from fastapi import UploadFile, HTTPException
from io import BytesIO
from app.utils.validators import validate_file_extension, validate_file_size, validate_upload_file
from app.config import settings


def test_validate_file_extension_valid():
    """Test valid file extensions"""
    is_valid, error = validate_file_extension("test.pdf")
    assert is_valid is True
    assert error == ""
    
    is_valid, error = validate_file_extension("test.docx")
    assert is_valid is True
    assert error == ""


def test_validate_file_extension_invalid():
    """Test invalid file extensions"""
    is_valid, error = validate_file_extension("test.txt")
    assert is_valid is False
    assert "not allowed" in error
    
    is_valid, error = validate_file_extension("test.jpg")
    assert is_valid is False


def test_validate_file_extension_empty():
    """Test empty filename"""
    is_valid, error = validate_file_extension("")
    assert is_valid is False
    assert "required" in error


def test_validate_file_size_valid():
    """Test valid file size"""
    content = b"x" * 1000  # 1KB
    file = UploadFile(filename="test.pdf", file=BytesIO(content))
    file.size = len(content)
    
    is_valid, error = validate_file_size(file)
    assert is_valid is True
    assert error == ""


def test_validate_file_size_invalid():
    """Test invalid file size (too large)"""
    content = b"x" * (settings.max_upload_size + 1)
    file = UploadFile(filename="test.pdf", file=BytesIO(content))
    file.size = len(content)
    
    is_valid, error = validate_file_size(file)
    assert is_valid is False
    assert "exceeds" in error.lower()


def test_validate_upload_file_valid():
    """Test valid upload file"""
    content = b"test content"
    file = UploadFile(filename="test.pdf", file=BytesIO(content))
    file.size = len(content)
    
    try:
        validate_upload_file(file)
        assert True  # Should not raise exception
    except Exception:
        pytest.fail("validate_upload_file raised an exception for valid file")


def test_validate_upload_file_invalid_extension():
    """Test invalid file extension raises exception"""
    content = b"test content"
    file = UploadFile(filename="test.txt", file=BytesIO(content))
    file.size = len(content)
    
    with pytest.raises(HTTPException):  # Should raise HTTPException
        validate_upload_file(file)

