"""
File handling service for upload, storage, and download
"""

import os
import uuid
import aiofiles
from typing import Optional
from pathlib import Path
from fastapi import UploadFile
from app.config import settings


class FileHandler:
    """Handle file operations"""
    
    def __init__(self):
        self.upload_dir = Path(settings.upload_dir)
        self.processed_dir = Path(settings.processed_dir)
        self.download_dir = Path(settings.download_dir)
        
        # Ensure directories exist
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        self.download_dir.mkdir(parents=True, exist_ok=True)
    
    async def save_uploaded_file(self, file: UploadFile) -> tuple[str, str]:
        """
        Save uploaded file and return file_id and filepath
        
        Args:
            file: UploadFile object
            
        Returns:
            Tuple of (file_id, filepath)
        """
        file_id = str(uuid.uuid4())
        file_ext = Path(file.filename).suffix
        filename = f"{file_id}{file_ext}"
        filepath = self.upload_dir / filename
        
        # Read file content
        content = await file.read()
        
        # Write to disk
        async with aiofiles.open(filepath, 'wb') as f:
            await f.write(content)
        
        return file_id, str(filepath)
    
    async def save_processed_content(self, file_id: str, content: str, extension: str = ".txt") -> str:
        """
        Save processed text content
        
        Args:
            file_id: Original file ID
            content: Text content to save
            extension: File extension
            
        Returns:
            Filepath where content was saved
        """
        filename = f"{file_id}_processed{extension}"
        filepath = self.processed_dir / filename
        
        async with aiofiles.open(filepath, 'w', encoding='utf-8') as f:
            await f.write(content)
        
        return str(filepath)
    
    async def save_modified_document(self, file_id: str, content: bytes, extension: str) -> str:
        """
        Save modified document for download
        
        Args:
            file_id: Original file ID
            content: Document content as bytes
            extension: File extension
            
        Returns:
            Filepath where document was saved
        """
        filename = f"{file_id}_modified{extension}"
        filepath = self.download_dir / filename
        
        async with aiofiles.open(filepath, 'wb') as f:
            await f.write(content)
        
        return str(filepath)
    
    def get_file_path(self, file_id: str) -> Optional[str]:
        """
        Get file path from file_id
        
        Args:
            file_id: File ID
            
        Returns:
            Filepath if exists, None otherwise
        """
        # Try to find file in upload directory
        for ext in settings.allowed_extensions:
            filepath = self.upload_dir / f"{file_id}{ext}"
            if filepath.exists():
                return str(filepath)
        
        return None
    
    def get_download_file_path(self, file_id: str) -> Optional[str]:
        """
        Get download file path from file_id
        
        Args:
            file_id: File ID
            
        Returns:
            Filepath if exists, None otherwise
        """
        for ext in settings.allowed_extensions:
            filepath = self.download_dir / f"{file_id}_modified{ext}"
            if filepath.exists():
                return str(filepath)
        
        return None
    
    async def read_file_content(self, filepath: str) -> bytes:
        """
        Read file content as bytes
        
        Args:
            filepath: Path to file
            
        Returns:
            File content as bytes
        """
        async with aiofiles.open(filepath, 'rb') as f:
            return await f.read()
    
    def get_file_size(self, filepath: str) -> int:
        """
        Get file size in bytes
        
        Args:
            filepath: Path to file
            
        Returns:
            File size in bytes
        """
        return os.path.getsize(filepath)


# Create singleton instance
file_handler = FileHandler()

