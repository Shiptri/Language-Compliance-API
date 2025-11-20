"""
Document parsing service for PDF and Word documents
"""

import io
from typing import Tuple
from pathlib import Path
from PyPDF2 import PdfReader
from docx import Document


class DocumentParser:
    """Parse PDF and Word documents to extract text"""
    
    def __init__(self):
        pass
    
    async def parse_document(self, filepath: str) -> Tuple[str, dict]:
        """
        Parse document based on file extension
        
        Args:
            filepath: Path to document file
            
        Returns:
            Tuple of (extracted_text, metadata)
        """
        file_ext = Path(filepath).suffix.lower()
        
        if file_ext == ".pdf":
            return await self.parse_pdf(filepath)
        elif file_ext == ".docx":
            return await self.parse_word(filepath)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")
    
    async def parse_pdf(self, filepath: str) -> Tuple[str, dict]:
        """
        Parse PDF document
        
        Args:
            filepath: Path to PDF file
            
        Returns:
            Tuple of (extracted_text, metadata)
        """
        try:
            with open(filepath, 'rb') as file:
                pdf_reader = PdfReader(file)
                
                # Extract text from all pages
                text_content = []
                total_pages = len(pdf_reader.pages)
                
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    text = page.extract_text()
                    if text.strip():
                        text_content.append(f"--- Page {page_num} ---\n{text}\n")
                
                full_text = "\n".join(text_content)
                
                # Extract metadata
                metadata = {
                    "total_pages": total_pages,
                    "format": "PDF",
                    "file_size": len(full_text),
                    "title": pdf_reader.metadata.get("/Title", "") if pdf_reader.metadata else "",
                    "author": pdf_reader.metadata.get("/Author", "") if pdf_reader.metadata else ""
                }
                
                return full_text, metadata
                
        except Exception as e:
            raise ValueError(f"Error parsing PDF: {str(e)}")
    
    async def parse_word(self, filepath: str) -> Tuple[str, dict]:
        """
        Parse Word document
        
        Args:
            filepath: Path to Word file
            
        Returns:
            Tuple of (extracted_text, metadata)
        """
        try:
            doc = Document(filepath)
            
            # Extract text from paragraphs
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)
            
            full_text = "\n".join(paragraphs)
            
            # Extract text from tables
            table_text = []
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(cell.text.strip())
                    if row_text:
                        table_text.append(" | ".join(row_text))
            
            if table_text:
                full_text += "\n\n--- Tables ---\n" + "\n".join(table_text)
            
            # Extract metadata
            core_props = doc.core_properties
            metadata = {
                "total_paragraphs": len(paragraphs),
                "total_tables": len(doc.tables),
                "format": "Word",
                "file_size": len(full_text),
                "title": core_props.title or "",
                "author": core_props.author or "",
                "created": str(core_props.created) if core_props.created else "",
                "modified": str(core_props.modified) if core_props.modified else ""
            }
            
            return full_text, metadata
            
        except Exception as e:
            raise ValueError(f"Error parsing Word document: {str(e)}")
    
    def get_document_sections(self, text: str) -> dict:
        """
        Identify document sections (introduction, body, conclusion, etc.)
        
        Args:
            text: Full document text
            
        Returns:
            Dictionary with section information
        """
        sections = {
            "introduction": [],
            "body": [],
            "conclusion": []
        }
        
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        
        # Simple heuristic: first few paragraphs as introduction, last as conclusion
        if len(paragraphs) > 3:
            sections["introduction"] = paragraphs[:2]
            sections["body"] = paragraphs[2:-1]
            sections["conclusion"] = paragraphs[-1:]
        else:
            sections["body"] = paragraphs
        
        return sections


# Create singleton instance
document_parser = DocumentParser()

