import logging
from typing import List, Optional
from src.models import Document, DocumentChunk, Embedding, SearchResult
from src.ocr.extractor import OCRExtractor, OCRExtractionError
from src.chunking.chunker import DocumentChunker, ChunkingError
from src.embeddings.generator import EmbeddingGenerator, EmbeddingError
from src.search.semantic_search import SemanticSearchEngine, SearchError
from src.logger import setup_logger

logger = setup_logger(__name__)

class PipelineError(Exception):
    """Raised when pipeline execution fails."""
    pass

class LegalDocumentNLPPipeline:
    """End-to-end pipeline orchestrator."""

    def __init__(self):
        self.logger = logger
        self.ocr_extractor = OCRExtractor()
        self.chunker = DocumentChunker()
        self.embedding_gen = EmbeddingGenerator()
        self.search_engine = SemanticSearchEngine()

        self.logger.info("Pipeline initialized successfully")

    def process_document(self, pdf_path: str) -> Document:
        """Complete pipeline: OCR → Chunking → Embedding → Storage."""

        self.logger.info(f"Starting document processing: {pdf_path}")

        try:
            # Step 1: OCR
            self.logger.info("Step 1: Extracting text via OCR")
            document = self.ocr_extractor.extract_from_pdf(pdf_path)
            self.logger.info(f"✓ OCR complete: {len(document.content)} chars extracted")

            # Step 2: Chunking
            self.logger.info("Step 2: Chunking document")
            chunks = self.chunker.chunk_document(document.id, document.content)
            self.logger.info(f"✓ Chunking complete: {len(chunks)} chunks created")

            # Update chunk indices
            for idx, chunk in enumerate(chunks):
                chunk.chunk_index = idx

            # Step 3: Embedding
            self.logger.info("Step 3: Generating embeddings")
            embeddings = self.embedding_gen.generate_embeddings(chunks)
            self.logger.info(f"✓ Embedding complete: {len(embeddings)} embeddings generated")

            # Step 4: Store in vector database
            self.logger.info("Step 4: Storing in vector database")
            chunks_dict = {chunk.id: chunk for chunk in chunks}
            self.search_engine.add_embeddings(embeddings, chunks_dict)
            self.logger.info("✓ Vector storage complete")

            self.logger.info(f"Document processing complete: {document.id}")
            return document

        except (OCRExtractionError, ChunkingError, EmbeddingError, SearchError) as e:
            self.logger.error(f"Pipeline failed at a known step: {e}")
            raise PipelineError(f"Pipeline execution failed: {e}") from e
        except Exception as e:
            self.logger.error(f"Unexpected pipeline error: {type(e).__name__}: {e}")
            raise PipelineError(f"Unexpected error during pipeline: {e}") from e

    def semantic_search(
        self,
        query: str,
        top_k: int = 5,
        min_similarity: float = 0.3
    ) -> List[SearchResult]:
        """Execute semantic search."""
        try:
            results = self.search_engine.search(query, top_k, min_similarity)
            return results
        except SearchError as e:
            self.logger.error(f"Search failed: {e}")
            raise PipelineError(f"Search failed: {e}") from e

    def get_stats(self) -> dict:
        """Get pipeline statistics."""
        return self.search_engine.get_stats()
