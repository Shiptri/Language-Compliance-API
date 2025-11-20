"""
Configuration settings for the application
"""

from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_title: str = "Language Compliance API"
    api_version: str = "1.0.0"
    
    # OpenAI Configuration
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4"
    openai_temperature: float = 0.3
    
    # File Upload Configuration
    max_upload_size: int = 10 * 1024 * 1024  # 10MB
    allowed_extensions: list = [".pdf", ".docx"]
    upload_dir: str = "uploads"
    processed_dir: str = "processed"
    download_dir: str = "downloads"
    
    # Compliance Guidelines
    compliance_guidelines: str = """
    English Writing Guidelines:
    1. Grammar: Ensure proper subject-verb agreement, correct verb tenses, and proper use of articles
    2. Sentence Structure: Maintain clear and concise sentences, avoid run-on sentences
    3. Clarity: Use clear and specific language, avoid ambiguous statements
    4. Punctuation: Proper use of commas, periods, semicolons, and other punctuation marks
    5. Spelling: Check for spelling errors and typos
    6. Consistency: Maintain consistent terminology and style throughout the document
    7. Active Voice: Prefer active voice over passive voice for clarity
    8. Word Choice: Use appropriate vocabulary for the intended audience
    """
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Create settings instance
settings = Settings()

# Ensure directories exist
os.makedirs(settings.upload_dir, exist_ok=True)
os.makedirs(settings.processed_dir, exist_ok=True)
os.makedirs(settings.download_dir, exist_ok=True)

