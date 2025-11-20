"""
Compliance checking API routes
"""

import time
from typing import Dict
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import FileResponse
from app.models import (
    UploadResponse,
    ComplianceCheckResponse,
    ModificationRequest,
    ModificationResponse,
    ErrorResponse,
    ComplianceReport
)
from app.services.file_handler import file_handler
from app.services.document_parser import document_parser
from app.services.ai_agent import ai_agent
from app.utils.validators import validate_upload_file
from app.config import settings


router = APIRouter(prefix="/api/v1", tags=["compliance"])


@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a document (PDF or Word) for compliance checking
    
    Args:
        file: Uploaded file
        
    Returns:
        UploadResponse with file_id and status
    """
    try:
        # Validate file
        validate_upload_file(file)
        
        # Save file
        file_id, filepath = await file_handler.save_uploaded_file(file)
        
        # Get file size
        file_size = file_handler.get_file_size(filepath)
        
        return UploadResponse(
            file_id=file_id,
            filename=file.filename,
            status="uploaded",
            message="File uploaded successfully",
            file_size=file_size
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading file: {str(e)}")


@router.post("/check-compliance/{file_id}", response_model=ComplianceCheckResponse)
async def check_compliance(file_id: str):
    """
    Check document compliance against English guidelines
    
    Args:
        file_id: File ID from upload
        
    Returns:
        ComplianceCheckResponse with compliance report
    """
    start_time = time.time()
    
    try:
        # Get file path
        filepath = file_handler.get_file_path(file_id)
        if not filepath:
            raise HTTPException(status_code=404, detail=f"File with ID {file_id} not found")
        
        # Parse document
        document_text, metadata = await document_parser.parse_document(filepath)
        
        # Save processed text
        await file_handler.save_processed_content(file_id, document_text)
        
        # Check compliance
        compliance_report = await ai_agent.check_compliance(document_text, metadata)
        
        processing_time = time.time() - start_time
        
        return ComplianceCheckResponse(
            file_id=file_id,
            compliance_status=compliance_report.compliance_status,
            score=compliance_report.score,
            total_issues=compliance_report.total_issues,
            report=compliance_report,
            processing_time=round(processing_time, 2)
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error checking compliance: {str(e)}")


@router.post("/modify/{file_id}", response_model=ModificationResponse)
async def modify_document(file_id: str, request: ModificationRequest):
    """
    Request AI to modify document for better compliance
    
    Args:
        file_id: File ID from upload
        request: Modification request with preferences
        
    Returns:
        ModificationResponse with modified file ID
    """
    start_time = time.time()
    
    try:
        # Get original file path
        original_filepath = file_handler.get_file_path(file_id)
        if not original_filepath:
            raise HTTPException(status_code=404, detail=f"File with ID {file_id} not found")
        
        # Parse original document
        document_text, metadata = await document_parser.parse_document(original_filepath)
        
        # Check compliance first
        compliance_report = await ai_agent.check_compliance(document_text, metadata)
        
        # Modify document
        modified_text = await ai_agent.modify_document(
            document_text,
            compliance_report,
            request.modification_preferences or {}
        )
        
        # Get file extension from original
        from pathlib import Path
        file_ext = Path(original_filepath).suffix
        
        # Save modified document (as text for now, could be converted back to PDF/Word)
        # For simplicity, saving as text file
        modified_file_id = f"{file_id}_modified"
        modified_filepath = await file_handler.save_modified_document(
            modified_file_id,
            modified_text.encode('utf-8'),
            ".txt"
        )
        
        processing_time = time.time() - start_time
        
        # Count modifications (simple heuristic: based on issues addressed)
        modifications_count = min(compliance_report.total_issues, 20)  # Estimate
        
        return ModificationResponse(
            file_id=file_id,
            modified_file_id=modified_file_id,
            status="completed",
            message="Document modified successfully",
            modifications_count=modifications_count,
            processing_time=round(processing_time, 2)
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error modifying document: {str(e)}")


@router.get("/download/{file_id}")
async def download_document(file_id: str):
    """
    Download modified document
    
    Args:
        file_id: Modified file ID from modification response
        
    Returns:
        File download response
    """
    try:
        # Try to find modified file
        filepath = file_handler.get_download_file_path(file_id)
        
        if not filepath:
            # Try original file
            filepath = file_handler.get_file_path(file_id.replace("_modified", ""))
        
        if not filepath:
            raise HTTPException(status_code=404, detail=f"File with ID {file_id} not found")
        
        return FileResponse(
            path=filepath,
            filename=filepath.split("/")[-1] if "/" in filepath else filepath.split("\\")[-1],
            media_type="application/octet-stream"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error downloading file: {str(e)}")


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "openai_configured": ai_agent.client is not None,
        "version": "1.0.0"
    }

