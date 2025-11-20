"""
File validation utilities
"""

import os
from typing import Tuple
from fastapi import UploadFile, HTTPException
from app.config import settings


def validate_file_extension(filename: str) -> Tuple[bool, str]:
    """
    Validate if file extension is allowed
    
    Args:
        filename: Name of the file
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not filename:
        return False, "Filename is required"
    
    file_ext = os.path.splitext(filename.lower())[1]
    
    if file_ext not in settings.allowed_extensions:
        return False, f"File extension '{file_ext}' is not allowed. Allowed extensions: {', '.join(settings.allowed_extensions)}"
    
    return True, ""


def validate_file_size(file: UploadFile) -> Tuple[bool, str]:
    """
    Validate if file size is within limits
    
    Args:
        file: UploadFile object
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if file.size and file.size > settings.max_upload_size:
        max_size_mb = settings.max_upload_size / (1024 * 1024)
        return False, f"File size exceeds maximum allowed size of {max_size_mb}MB"
    
    return True, ""


def validate_upload_file(file: UploadFile) -> None:
    """
    Validate uploaded file (extension and size)
    
    Args:
        file: UploadFile object
        
    Raises:
        HTTPException: If validation fails
    """
    # Validate extension
    is_valid, error_msg = validate_file_extension(file.filename)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    # Validate size
    is_valid, error_msg = validate_file_size(file)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)

