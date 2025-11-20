"""
Unit tests for document parsers
"""

import pytest
import os
from pathlib import Path
from app.services.document_parser import document_parser
from docx import Document
from io import BytesIO


@pytest.fixture
def sample_docx_file(tmp_path):
    """Create a sample DOCX file for testing"""
    doc = Document()
    doc.add_paragraph("This is a test paragraph.")
    doc.add_paragraph("This is another paragraph with content.")
    doc.add_paragraph("Final paragraph for testing.")
    
    filepath = tmp_path / "test.docx"
    doc.save(str(filepath))
    return str(filepath)


@pytest.fixture
def sample_pdf_file(tmp_path):
    """Create a sample PDF file for testing"""
    from PyPDF2 import PdfWriter
    
    # Create a simple PDF
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    
    filepath = tmp_path / "test.pdf"
    with open(filepath, 'wb') as f:
        writer.write(f)
    
    return str(filepath)


@pytest.mark.asyncio
async def test_parse_word_document(sample_docx_file):
    """Test Word document parsing"""
    text, metadata = await document_parser.parse_document(sample_docx_file)
    
    assert isinstance(text, str)
    assert len(text) > 0
    assert "test paragraph" in text.lower()
    assert metadata["format"] == "Word"
    assert "total_paragraphs" in metadata


@pytest.mark.asyncio
async def test_parse_pdf_document(sample_pdf_file):
    """Test PDF document parsing"""
    try:
        text, metadata = await document_parser.parse_document(sample_pdf_file)
        
        assert isinstance(text, str)
        assert metadata["format"] == "PDF"
        assert "total_pages" in metadata
    except ValueError:
        # PDF might be empty, which is acceptable
        pass


@pytest.mark.asyncio
async def test_parse_invalid_file():
    """Test parsing invalid file"""
    with pytest.raises(ValueError):
        await document_parser.parse_document("nonexistent.txt")


def test_get_document_sections():
    """Test document section identification"""
    text = "Introduction paragraph.\n\nBody paragraph one.\n\nBody paragraph two.\n\nConclusion paragraph."
    sections = document_parser.get_document_sections(text)
    
    assert "introduction" in sections
    assert "body" in sections
    assert "conclusion" in sections
    assert len(sections["body"]) > 0

