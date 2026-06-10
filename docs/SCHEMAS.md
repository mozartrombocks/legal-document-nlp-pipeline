# Data Schemas

## Document
Represents a raw extracted document.

```json
{
  "id": "uuid",
  "filename": "contract.pdf",
  "file_path": "/path/to/contract.pdf",
  "content": "Full extracted text...",
  "page_count": 12,
  "extracted_at": "2024-01-15T10:30:00",
  "metadata": {
    "file_size_bytes": 524288,
    "ocr_language": "eng"
  }
}
```

## DocumentChunk
Represents a semantic chunk of a document.

```json
{
  "id": "uuid",
  "document_id": "uuid",
  "chunk_index": 0,
  "content": "Chunk text content...",
  "tokens": 128,
  "char_start": 0,
  "char_end": 512,
  "created_at": "2024-01-15T10:30:00"
}
```

## Embedding
Represents a vector embedding of a chunk.

```json
{
  "id": "emb_uuid",
  "chunk_id": "uuid",
  "vector": [0.123, -0.456, ...],
  "model": "sentence-transformers/all-MiniLM-L6-v2",
  "dimension": 384,
  "created_at": "2024-01-15T10:30:00"
}
```

## SearchResult
Represents a semantic search result.

```json
{
  "chunk_id": "uuid",
  "document_id": "uuid",
  "content": "Relevant chunk text...",
  "similarity_score": 0.87,
  "metadata": {
    "chunk_id": "uuid",
    "document_id": "uuid",
    "chunk_index": 0,
    "char_start": 0,
    "char_end": 512
  }
}
```

## Configuration
Environment variables control pipeline behavior:

| Variable | Default | Description |
|----------|---------|-------------|
| OCR_LANGUAGE | eng | Tesseract language |
| CHUNK_SIZE | 512 | Characters per chunk |
| CHUNK_OVERLAP | 128 | Overlap between chunks |
| EMBEDDING_MODEL | all-MiniLM-L6-v2 | Sentence transformer model |
| EMBEDDING_DEVICE | cpu | Device (cpu/cuda) |
| VECTOR_DB_PATH | ./chroma_db | Vector store location |
