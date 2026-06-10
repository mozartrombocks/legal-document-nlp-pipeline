"""
Main FastAPI application for Legal Document NLP Pipeline.
Provides REST endpoints for document processing and semantic search.
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import tempfile
from pathlib import Path
from src.pipeline import LegalDocumentNLPPipeline, PipelineError
from src.models import SearchResult
from src.logger import setup_logger

logger = setup_logger(__name__)
app = FastAPI(title="Legal Document NLP Pipeline", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize pipeline
try:
    pipeline = LegalDocumentNLPPipeline()
except Exception as e:
    logger.error(f"Failed to initialize pipeline: {e}")
    raise

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        stats = pipeline.get_stats()
        return {
            "status": "healthy",
            "pipeline": "ready",
            "vector_store": stats
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail="Pipeline unhealthy")

@app.post("/process")
async def process_document(file: UploadFile = File(...)):
    """Upload and process a PDF document."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files supported")

    try:
        # Save temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name

        # Process document
        document = pipeline.process_document(tmp_path)

        # Cleanup
        Path(tmp_path).unlink()

        return {
            "document_id": document.id,
            "filename": document.filename,
            "pages": document.page_count,
            "characters_extracted": len(document.content),
            "message": "Document processed successfully"
        }
    except PipelineError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Document processing failed: {e}")
        raise HTTPException(status_code=500, detail="Processing failed")

@app.get("/search")
async def semantic_search(
    query: str = Query(..., min_length=1, max_length=500),
    top_k: int = Query(5, ge=1, le=20),
    min_similarity: float = Query(0.3, ge=0.0, le=1.0)
) -> List[SearchResult]:
    """Semantic search across processed documents."""
    try:
        results = pipeline.semantic_search(query, top_k, min_similarity)
        return results
    except PipelineError as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def get_statistics():
    """Get pipeline statistics."""
    try:
        return pipeline.get_stats()
    except Exception as e:
        logger.error(f"Stats retrieval failed: {e}")
        raise HTTPException(status_code=500, detail="Could not retrieve stats")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
