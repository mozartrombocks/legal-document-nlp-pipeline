from typing import Optional
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    """Application configuration with type hints."""

    # OCR settings
    ocr_language: str = "eng"
    pdf_timeout: int = 300

    # Chunking settings
    chunk_size: int = 512
    chunk_overlap: int = 128
    min_chunk_length: int = 50

    # Embedding settings
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_batch_size: int = 32
    embedding_device: str = "cpu"

    # Vector store settings
    vector_db_path: str = "./chroma_db"
    collection_name: str = "legal_documents"

    # Logging
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    # Environment
    environment: str = "development"

    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
