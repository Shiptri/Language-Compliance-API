"""
Unit tests for AI agent
"""

import pytest
import os
from app.services.ai_agent import ai_agent
from app.models import ComplianceReport, ComplianceStatus


@pytest.mark.asyncio
async def test_basic_compliance_check():
    """Test basic compliance check (fallback mode)"""
    document_text = """
    This is a test document. It contains multiple sentences.
    Some sentences might be too long and need to be broken down into smaller parts for better readability and comprehension by the readers.
    """
    
    report = await ai_agent.check_compliance(document_text)
    
    assert isinstance(report, ComplianceReport)
    assert report.compliance_status in [ComplianceStatus.COMPLIANT, ComplianceStatus.NON_COMPLIANT]
    assert 0 <= report.score <= 100
    assert report.total_issues >= 0


@pytest.mark.asyncio
async def test_compliance_check_empty_document():
    """Test compliance check with empty document"""
    document_text = ""
    
    report = await ai_agent.check_compliance(document_text)
    
    assert isinstance(report, ComplianceReport)
    assert report.compliance_status == ComplianceStatus.NON_COMPLIANT
    assert report.score == 0
    assert report.total_issues > 0


@pytest.mark.asyncio
async def test_compliance_check_short_document():
    """Test compliance check with short valid document"""
    document_text = "This is a short document. It has good grammar and clear sentences."
    
    report = await ai_agent.check_compliance(document_text)
    
    assert isinstance(report, ComplianceReport)
    assert report.compliance_status in [ComplianceStatus.COMPLIANT, ComplianceStatus.NON_COMPLIANT]
    assert 0 <= report.score <= 100


@pytest.mark.asyncio
async def test_basic_modification():
    """Test basic document modification (fallback mode)"""
    document_text = "This is a test document with some content."
    
    report = await ai_agent.check_compliance(document_text)
    
    modified_text = await ai_agent.modify_document(document_text, report, {})
    
    assert isinstance(modified_text, str)
    assert len(modified_text) > 0


@pytest.mark.asyncio
async def test_modification_with_issues():
    """Test modification when compliance issues exist"""
    document_text = """
    This is a very long sentence that goes on and on without proper punctuation or breaks which makes it difficult to read and understand what the author is trying to convey to the readers of this document.
    """
    
    report = await ai_agent.check_compliance(document_text)
    
    modified_text = await ai_agent.modify_document(document_text, report, {})
    
    assert isinstance(modified_text, str)
    assert len(modified_text) > 0

