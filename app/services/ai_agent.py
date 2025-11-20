"""
AI agent service for compliance checking and document modification
"""

import json
from typing import Dict, List, Optional
from openai import OpenAI
from app.config import settings
from app.models import ComplianceReport, ComplianceStatus, ComplianceIssue, IssueType


class AIAgent:
    """AI agent for compliance checking and document modification"""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None
        self.model = settings.openai_model
        self.temperature = settings.openai_temperature
    
    async def check_compliance(self, document_text: str, metadata: dict = None) -> ComplianceReport:
        """
        Check document compliance against English guidelines
        
        Args:
            document_text: Extracted text from document
            metadata: Document metadata
            
        Returns:
            ComplianceReport object
        """
        if not self.client:
            # Fallback to basic checking if OpenAI is not configured
            return self._basic_compliance_check(document_text)
        
        try:
            # Prepare prompt for compliance checking
            prompt = self._create_compliance_check_prompt(document_text)
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert English language compliance checker. Analyze documents for compliance with English writing guidelines and provide detailed, structured feedback."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                response_format={"type": "json_object"}
            )
            
            # Parse response
            result = json.loads(response.choices[0].message.content)
            
            # Convert to ComplianceReport
            return self._parse_compliance_result(result, document_text)
            
        except Exception as e:
            # Fallback to basic checking on error
            print(f"Error in AI compliance check: {str(e)}")
            return self._basic_compliance_check(document_text)
    
    def _create_compliance_check_prompt(self, document_text: str) -> str:
        """Create prompt for compliance checking"""
        return f"""
Analyze the following document for compliance with English writing guidelines.

Guidelines:
{settings.compliance_guidelines}

Document Text:
{document_text[:8000]}  # Limit to avoid token limits

Please provide a comprehensive compliance analysis in JSON format with the following structure:
{{
    "compliance_status": "compliant" | "non-compliant" | "needs-review",
    "score": 0-100,
    "total_issues": number,
    "issues": [
        {{
            "type": "grammar" | "clarity" | "structure" | "punctuation" | "spelling" | "consistency" | "style",
            "severity": "critical" | "high" | "medium" | "low",
            "location": "page X, paragraph Y" or "section Z",
            "original_text": "exact text with issue",
            "suggested_text": "corrected text",
            "explanation": "detailed explanation",
            "rule_violated": "specific guideline rule"
        }}
    ],
    "recommendations": ["recommendation1", "recommendation2"],
    "summary": "Overall compliance summary"
}}
"""
    
    def _parse_compliance_result(self, result: dict, document_text: str) -> ComplianceReport:
        """Parse AI response into ComplianceReport"""
        issues = result.get("issues", [])
        
        # Categorize issues
        categorized_issues = {
            "grammar": [],
            "clarity": [],
            "structure": [],
            "punctuation": [],
            "spelling": [],
            "consistency": [],
            "style": []
        }
        
        for issue_data in issues:
            issue_type = issue_data.get("type", "grammar")
            issue = ComplianceIssue(
                type=IssueType(issue_type) if issue_type in [e.value for e in IssueType] else IssueType.GRAMMAR,
                severity=issue_data.get("severity", "medium"),
                location=issue_data.get("location", "Unknown"),
                original_text=issue_data.get("original_text", ""),
                suggested_text=issue_data.get("suggested_text"),
                explanation=issue_data.get("explanation", ""),
                rule_violated=issue_data.get("rule_violated", "")
            )
            
            if issue_type in categorized_issues:
                categorized_issues[issue_type].append(issue)
            else:
                categorized_issues["grammar"].append(issue)
        
        compliance_status = ComplianceStatus(result.get("compliance_status", "non-compliant"))
        
        return ComplianceReport(
            compliance_status=compliance_status,
            score=result.get("score", 0),
            total_issues=result.get("total_issues", len(issues)),
            grammar_issues=categorized_issues["grammar"],
            clarity_issues=categorized_issues["clarity"],
            structure_issues=categorized_issues["structure"],
            punctuation_issues=categorized_issues["punctuation"],
            spelling_issues=categorized_issues["spelling"],
            consistency_issues=categorized_issues["consistency"],
            style_issues=categorized_issues["style"],
            recommendations=result.get("recommendations", []),
            summary=result.get("summary", "Compliance check completed")
        )
    
    def _basic_compliance_check(self, document_text: str) -> ComplianceReport:
        """Basic compliance check without AI (fallback)"""
        # Simple heuristic-based checking
        issues = []
        score = 100
        
        # Check for basic issues
        paragraphs = [p.strip() for p in document_text.split("\n\n") if p.strip()]
        
        # Check sentence length (simple heuristic)
        for i, para in enumerate(paragraphs[:10]):  # Check first 10 paragraphs
            sentences = para.split(".")
            for sentence in sentences:
                if len(sentence.split()) > 50:
                    issues.append(ComplianceIssue(
                        type=IssueType.STRUCTURE,
                        severity="medium",
                        location=f"Paragraph {i+1}",
                        original_text=sentence[:100] + "...",
                        explanation="Sentence is too long and may reduce clarity",
                        rule_violated="Sentence Structure: Maintain clear and concise sentences"
                    ))
                    score -= 2
        
        # Basic validation
        if len(paragraphs) == 0:
            issues.append(ComplianceIssue(
                type=IssueType.CLARITY,
                severity="critical",
                location="Document",
                original_text="",
                explanation="Document appears to be empty or unreadable",
                rule_violated="Clarity: Document must contain readable content"
            ))
            score = 0
        
        compliance_status = ComplianceStatus.COMPLIANT if score >= 80 else ComplianceStatus.NON_COMPLIANT
        
        return ComplianceReport(
            compliance_status=compliance_status,
            score=max(0, score),
            total_issues=len(issues),
            structure_issues=[i for i in issues if i.type == IssueType.STRUCTURE],
            clarity_issues=[i for i in issues if i.type == IssueType.CLARITY],
            recommendations=["Review document with AI-powered tools for comprehensive checking"],
            summary="Basic compliance check completed. For detailed analysis, ensure OpenAI API key is configured."
        )
    
    async def modify_document(self, document_text: str, compliance_report: ComplianceReport, preferences: dict = None) -> str:
        """
        Modify document to improve compliance
        
        Args:
            document_text: Original document text
            compliance_report: Compliance report with issues
            preferences: Modification preferences
            
        Returns:
            Modified document text
        """
        if not self.client:
            # Fallback: apply simple fixes
            return self._basic_modification(document_text, compliance_report)
        
        try:
            # Prepare modification prompt
            prompt = self._create_modification_prompt(document_text, compliance_report, preferences)
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert English language editor. Modify documents to improve compliance with English writing guidelines while preserving the original meaning and style."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature
            )
            
            modified_text = response.choices[0].message.content
            return modified_text
            
        except Exception as e:
            print(f"Error in AI document modification: {str(e)}")
            return self._basic_modification(document_text, compliance_report)
    
    def _create_modification_prompt(self, document_text: str, compliance_report: ComplianceReport, preferences: dict) -> str:
        """Create prompt for document modification"""
        issues_summary = "\n".join([
            f"- {issue.type.value}: {issue.explanation} (Location: {issue.location})"
            for issue_list in [
                compliance_report.grammar_issues,
                compliance_report.clarity_issues,
                compliance_report.structure_issues,
                compliance_report.punctuation_issues,
                compliance_report.spelling_issues
            ]
            for issue in issue_list[:10]  # Limit issues
        ])
        
        return f"""
Modify the following document to address compliance issues while preserving the original meaning and intent.

Document Text:
{document_text[:8000]}

Compliance Issues to Address:
{issues_summary}

Guidelines:
{settings.compliance_guidelines}

Modification Preferences:
{preferences or {}}

Please provide the modified document text that addresses the identified issues. Only return the modified text without additional commentary.
"""
    
    def _basic_modification(self, document_text: str, compliance_report: ComplianceReport) -> str:
        """Basic modification without AI (fallback)"""
        # Apply simple fixes from suggestions
        modified_text = document_text
        
        # Apply suggested text replacements where available
        for issue_list in [
            compliance_report.grammar_issues,
            compliance_report.clarity_issues,
            compliance_report.structure_issues
        ]:
            for issue in issue_list:
                if issue.suggested_text and issue.original_text in modified_text:
                    modified_text = modified_text.replace(issue.original_text, issue.suggested_text, 1)
        
        return modified_text


# Create singleton instance
ai_agent = AIAgent()

