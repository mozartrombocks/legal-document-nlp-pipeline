import logging
import re
from typing import List, Tuple
from uuid import uuid4
from src.models import DocumentChunk
from src.logger import setup_logger

logger = setup_logger(__name__)

class ChunkingError(Exception):
    """Raised when chunking fails."""
    pass

class DocumentChunker:
    """Chunks documents with semantic awareness and validation."""

    def __init__(
        self,
        chunk_size: int = 512,
        overlap: int = 128,
        min_length: int = 50
    ):
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.min_length = min_length
        self.logger = logger

    def chunk_document(
        self,
        document_id: str,
        content: str
    ) -> List[DocumentChunk]:
        """Split document into semantic chunks."""

        if not content or len(content.strip()) < self.min_length:
            raise ChunkingError("Content too short to chunk")

        self.logger.info(f"Chunking document {document_id}")

        # Preprocess content
        content = self._clean_content(content)

        # Try semantic chunking first
        chunks = self._chunk_by_paragraphs(content, document_id)

        if not chunks:
            # Fallback to sliding window
            self.logger.info(f"Semantic chunking produced no chunks, using sliding window")
            chunks = self._chunk_sliding_window(content, document_id)

        # Validate chunks
        self._validate_chunks(chunks)

        self.logger.info(f"Created {len(chunks)} chunks for document {document_id}")
        return chunks

    def _clean_content(self, content: str) -> str:
        """Clean and normalize text."""
        # Remove extra whitespace
        content = re.sub(r'\s+', ' ', content)
        # Remove special characters but keep punctuation
        content = re.sub(r'[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F-\x9F]', '', content)
        return content.strip()

    def _chunk_by_paragraphs(
        self,
        content: str,
        document_id: str
    ) -> List[DocumentChunk]:
        """Split by paragraphs and sentences for semantic chunking."""

        # Split by double newlines or periods
        paragraphs = re.split(r'\n\n+|(?<=[.!?])\s+', content)
        chunks = []
        current_chunk = ""
        start_idx = 0

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            # If paragraph itself is larger than chunk_size, split it
            if len(para) > self.chunk_size:
                if current_chunk:
                    chunks.append(self._create_chunk(document_id, current_chunk, start_idx))
                    current_chunk = ""

                # Split large paragraph into sentences
                for chunk_text in self._chunk_by_sentences(para, self.chunk_size):
                    chunks.append(self._create_chunk(document_id, chunk_text, start_idx))
                    start_idx += len(chunk_text)
            else:
                # Add paragraph to current chunk if it fits
                test_chunk = f"{current_chunk} {para}".strip()

                if len(test_chunk) > self.chunk_size:
                    if current_chunk:
                        chunks.append(self._create_chunk(document_id, current_chunk, start_idx))
                        start_idx += len(current_chunk)
                    current_chunk = para
                else:
                    current_chunk = test_chunk

        if current_chunk:
            chunks.append(self._create_chunk(document_id, current_chunk, start_idx))

        return chunks

    def _chunk_by_sentences(self, text: str, max_size: int) -> List[str]:
        """Split text into sentences."""
        sentences = re.split(r'(?<=[.!?])\s+', text)
        chunks = []
        current = ""

        for sentence in sentences:
            if len(f"{current} {sentence}".strip()) > max_size:
                if current:
                    chunks.append(current)
                current = sentence
            else:
                current = f"{current} {sentence}".strip()

        if current:
            chunks.append(current)

        return chunks

    def _chunk_sliding_window(
        self,
        content: str,
        document_id: str
    ) -> List[DocumentChunk]:
        """Fallback sliding window chunking."""
        chunks = []

        for i in range(0, len(content), self.chunk_size - self.overlap):
            end = min(i + self.chunk_size, len(content))
            chunk_text = content[i:end]

            if len(chunk_text.strip()) >= self.min_length:
                chunks.append(self._create_chunk(document_id, chunk_text, i))

        return chunks

    def _create_chunk(
        self,
        document_id: str,
        content: str,
        char_start: int
    ) -> DocumentChunk:
        """Create a DocumentChunk object."""
        return DocumentChunk(
            id=str(uuid4()),
            document_id=document_id,
            chunk_index=0,  # Will be set later
            content=content,
            tokens=len(content) // 4,
            char_start=char_start,
            char_end=char_start + len(content)
        )

    def _validate_chunks(self, chunks: List[DocumentChunk]) -> None:
        """Validate chunk quality."""
        for chunk in chunks:
            if len(chunk.content.strip()) < self.min_length:
                raise ChunkingError(f"Chunk too short: {len(chunk.content)} chars")
