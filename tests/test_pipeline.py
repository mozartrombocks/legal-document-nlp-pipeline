import pytest
from pathlib import Path
from src.pipeline import LegalDocumentNLPPipeline, PipelineError
from src.models import Document, SearchResult

@pytest.fixture
def pipeline():
    return LegalDocumentNLPPipeline()

@pytest.fixture
def sample_pdf(tmp_path):
    """Create a sample PDF for testing (use actual test PDFs in production)."""
    # For real testing, provide actual PDF files
    return tmp_path / "sample.pdf"

def test_pipeline_initialization(pipeline):
    """Test pipeline initializes without errors."""
    assert pipeline.ocr_extractor is not None
    assert pipeline.chunker is not None
    assert pipeline.embedding_gen is not None
    assert pipeline.search_engine is not None

def test_semantic_search(pipeline):
    """Test semantic search functionality."""
    # Assumes vector store has data from prior processing
    query = "contract termination clause"
    results = pipeline.semantic_search(query, top_k=5)

    assert isinstance(results, list)
    for result in results:
        assert isinstance(result, SearchResult)
        assert 0.0 <= result.similarity_score <= 1.0

def test_get_stats(pipeline):
    """Test statistics retrieval."""
    stats = pipeline.get_stats()
    assert isinstance(stats, dict)
    assert "total_embeddings" in stats
