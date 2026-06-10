# Quick Start Reference

**TL;DR** — Get the Legal Document NLP Pipeline running in 5 minutes.

## 30-Second Overview

Complete data engineering pipeline for legal documents:
- **Input:** PDF files
- **Output:** Semantic search over document chunks
- **Tech:** Python, FastAPI, Docker, Chroma vector DB, sentence-transformers

## Fastest Start (Docker)

```bash
# Development with hot reload
docker-compose -f docker-compose.dev.yml up --build

# Then visit: http://localhost:8000/docs
```

Done. API is live.

## Local Setup (Windows)

```powershell
# 1. Install Tesseract
# Download: https://github.com/UB-Mannheim/tesseract/wiki
# Install and add C:\Program Files\Tesseract-OCR to PATH

# 2. Setup Python
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 3. Run API
python main.py

# 4. Visit http://localhost:8000/docs
```

## Common Tasks

### Upload & Process PDF
```bash
curl -F "file=@contract.pdf" http://localhost:8000/process
```

### Search for Legal Concepts
```bash
curl "http://localhost:8000/search?query=termination+clause&top_k=5"
```

### Check Pipeline Status
```bash
curl http://localhost:8000/health
```

### View Logs
```bash
docker-compose -f docker-compose.dev.yml logs -f
```

## Project Structure (15 files that matter)

```
src/
├── ocr/extractor.py          # PDF → text
├── chunking/chunker.py       # Text → chunks
├── embeddings/generator.py   # Chunks → vectors
├── search/semantic_search.py # Vectors → search
├── models.py                 # Data schemas
├── pipeline.py              # Orchestrator
└── config.py, logger.py

main.py                       # FastAPI server
tests/test_pipeline.py       # Tests
requirements.txt             # Dependencies
Dockerfile, docker-compose   # Container setup
```

## Configuration

Edit `.env`:
```env
CHUNK_SIZE=512              # Chars per chunk
EMBEDDING_DEVICE=cpu        # or cuda
LOG_LEVEL=INFO             # or DEBUG
```

## Error? Check This

| Problem | Solution |
|---------|----------|
| Tesseract not found | Add to PATH or use Docker |
| Port 8000 in use | Change `ports: ["8001:8000"]` in docker-compose |
| Out of memory | Reduce `EMBEDDING_BATCH_SIZE` |
| No results | Lower `min_similarity` in search request |

## Push to GitHub

```powershell
git init
git add .
git commit -m "Initial commit: Legal Document NLP Pipeline"
git remote add origin https://github.com/YOUR_USERNAME/legal-document-nlp-pipeline.git
git branch -M main
git push -u origin main
```

See `GITHUB_SETUP.md` for detailed instructions.

## Testing

```bash
pytest                    # Run all tests
pytest -v                # Verbose
pytest --cov=src        # With coverage
```

## Production Deploy

```bash
docker-compose -f docker-compose.prod.yml up -d
docker-compose -f docker-compose.prod.yml logs -f
```

Features:
- Multi-stage build (65% smaller)
- Non-root user
- Resource limits
- Health checks
- Persistent volumes

## Key Files

| File | Purpose |
|------|---------|
| `README.md` | Full documentation |
| `DOCKER_SETUP.md` | Windows Docker guide |
| `GITHUB_SETUP.md` | Git & GitHub workflow |
| `docs/SCHEMAS.md` | Data structure docs |
| `DOCKER_SETUP.md` | Troubleshooting |

## API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Pipeline status |
| `/process` | POST | Upload & process PDF |
| `/search` | GET | Semantic search |
| `/stats` | GET | Vector store stats |
| `/docs` | GET | Swagger documentation |

## Making Changes

```bash
# Edit code
code src/chunking/chunker.py

# Test
pytest

# Commit
git commit -am "fix: improve chunking"

# Push
git push origin main
```

## Next Steps

1. ✅ Run locally or in Docker
2. ✅ Upload sample PDFs via `/process`
3. ✅ Test search with `/search`
4. ✅ Push to GitHub
5. ✅ Monitor logs for errors
6. ✅ Tune hyperparameters in `.env`

## Useful Commands

```bash
# Docker
make dev                    # Start development
make prod                   # Start production
make logs                   # View logs
make test                   # Run tests
make clean                  # Cleanup

# Git
git status                  # Check status
git log --oneline          # View commits
git diff src/              # View changes
git push origin main       # Push

# Python
python main.py             # Run API
pytest -v                  # Run tests
black src/                 # Format code
```

## Stack Summary

- **Language:** Python 3.11
- **Web:** FastAPI + Uvicorn
- **ML:** sentence-transformers (embeddings)
- **Database:** Chroma (vector store)
- **Validation:** Pydantic
- **Testing:** pytest
- **Containerization:** Docker + docker-compose
- **OCR:** Tesseract

## Performance

- **OCR:** 5-10 sec/page
- **Chunking:** 100ms per MB
- **Embedding:** 200ms per 32 chunks
- **Search:** 10ms per query

## Support

- Check `README.md` for full docs
- Check `DOCKER_SETUP.md` for Docker issues
- Run `pytest -v` to validate setup
- View logs: `docker-compose logs -f`

---

**Everything else is documented. Just start and explore!**
