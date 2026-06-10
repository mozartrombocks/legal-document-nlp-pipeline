from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, validator

class Document(BaseModel):
    """Represents a raw document."""
    id: str
    filename: str
    file_path: str
    content: str
    page_count: Optional[int] = None
    extracted_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: dict = Field(default_factory=dict)

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}

class DocumentChunk(BaseModel):
    """Represents a chunk of a document."""
    id: str
    document_id: str
    chunk_index: int
    content: str
    tokens: int
    char_start: int
    char_end: int
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @validator("tokens", pre=True, always=True)
    def calculate_tokens(cls, v: int, values: dict) -> int:
        """Rough token estimation: 1 token ≈ 4 chars."""
        if v is None:
            return len(values.get("content", "")) // 4
        return v

class Embedding(BaseModel):
    """Represents an embedding vector."""
    id: str
    chunk_id: str
    vector: List[float]
    model: str
    dimension: int
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @validator("dimension", pre=True, always=True)
    def set_dimension(cls, v: int, values: dict) -> int:
        if v is None:
            return len(values.get("vector", []))
        return v

class SearchResult(BaseModel):
    """Search result with similarity score."""
    chunk_id: str
    document_id: str
    content: str
    similarity_score: float = Field(ge=0.0, le=1.0)
    metadata: dict = Field(default_factory=dict)
