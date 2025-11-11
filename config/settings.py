"""
Application Configuration Management
"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings from environment variables"""
    
    # Paths
    BASE_DIR: Path = Path(__file__).parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    UPLOAD_DIR: Path = DATA_DIR / "uploads"
    EXPORT_DIR: Path = DATA_DIR / "exports"
    PROCESSED_DIR: Path = DATA_DIR / "processed"
    
    # API Keys
    ANTHROPIC_API_KEY: str
    OPENAI_API_KEY: str = ""
    PINECONE_API_KEY: str
    
    # Pinecone Configuration
    PINECONE_ENVIRONMENT: str = "us-east-1"
    PINECONE_INDEX_NAME: str = "survey-insights"
    
    # Model Configuration
    CLAUDE_MODEL: str = "claude-sonnet-4-20250514"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    TEMPERATURE: float = 0.3
    MAX_TOKENS: int = 4096
    
    # Application Settings
    DEBUG_MODE: bool = False
    LOG_LEVEL: str = "INFO"
    MAX_FILE_SIZE_MB: int = 100
    SESSION_TIMEOUT_MINUTES: int = 120
    
    # Analysis Settings
    MAX_DATASET_ROWS: int = 100000
    MAX_DATASET_COLUMNS: int = 500
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    TOP_K_RETRIEVAL: int = 5
    
    # File Validation
    ALLOWED_PDF_EXTENSIONS: list = ['.pdf']
    ALLOWED_CSV_EXTENSIONS: list = ['.csv', '.xlsx', '.xls']
    
    @property
    def max_file_size_bytes(self) -> int:
        """Get max file size in bytes"""
        return self.MAX_FILE_SIZE_MB * 1024 * 1024
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create directories
        self.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        self.EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        self.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()