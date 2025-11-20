"""
Pydantic models for request/response validation
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class ComplianceStatus(str, Enum):
    """Compliance status enumeration"""
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non-compliant"
    NEEDS_REVIEW = "needs-review"


class IssueType(str, Enum):
    """Issue type enumeration"""
    GRAMMAR = "grammar"
    CLARITY = "clarity"
    STRUCTURE = "structure"
    PUNCTUATION = "punctuation"
    SPELLING = "spelling"
    CONSISTENCY = "consistency"
    STYLE = "style"


class ComplianceIssue(BaseModel):
    """Individual compliance issue"""
    type: IssueType
    severity: str = Field(..., description="Severity level: critical, high, medium, low")
    location: str = Field(..., description="Location in document (page/paragraph)")
    original_text: str = Field(..., description="Original text with issue")
    suggested_text: Optional[str] = Field(None, description="Suggested correction")
    explanation: str = Field(..., description="Explanation of the issue")
    rule_violated: str = Field(..., description="Which guideline rule was violated")


class ComplianceReport(BaseModel):
    """Compliance checking report"""
    compliance_status: ComplianceStatus
    score: int = Field(..., ge=0, le=100, description="Compliance score out of 100")
    total_issues: int = Field(..., ge=0)
    grammar_issues: List[ComplianceIssue] = []
    clarity_issues: List[ComplianceIssue] = []
    structure_issues: List[ComplianceIssue] = []
    punctuation_issues: List[ComplianceIssue] = []
    spelling_issues: List[ComplianceIssue] = []
    consistency_issues: List[ComplianceIssue] = []
    style_issues: List[ComplianceIssue] = []
    recommendations: List[str] = []
    summary: str = Field(..., description="Overall summary of compliance")


class UploadResponse(BaseModel):
    """Response for file upload"""
    file_id: str
    filename: str
    status: str
    message: str
    file_size: int


class ComplianceCheckResponse(BaseModel):
    """Response for compliance check"""
    file_id: str
    compliance_status: ComplianceStatus
    score: int
    total_issues: int
    report: ComplianceReport
    processing_time: float


class ModificationRequest(BaseModel):
    """Request for document modification"""
    include_suggestions: bool = True
    modification_preferences: Optional[Dict[str, Any]] = Field(
        None, 
        description="Preferences for modifications (e.g., preserve_formatting, style_preference)"
    )


class ModificationResponse(BaseModel):
    """Response for document modification"""
    file_id: str
    modified_file_id: str
    status: str
    message: str
    modifications_count: int
    processing_time: float


class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    detail: Optional[str] = None
    code: Optional[str] = None

