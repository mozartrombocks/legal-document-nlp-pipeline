import logging
import numpy as np
from typing import List, Dict, Optional
from sentence_transformers import SentenceTransformer
from src.models import DocumentChunk, Embedding
from src.config import settings
from src.logger import setup_logger

logger = setup_logger(__name__)

class EmbeddingError(Exception):
    """Raised when embedding generation fails."""
    pass

class EmbeddingGenerator:
    """Generates embeddings for document chunks."""

    def __init__(self, model_name: Optional[str] = None):
        self.model_name = model_name or settings.embedding_model
        self.device = settings.embedding_device
        self.batch_size = settings.embedding_batch_size
        self.logger = logger

        self.logger.info(f"Loading embedding model: {self.model_name}")
        try:
            self.model = SentenceTransformer(self.model_name, device=self.device)
            self.embedding_dim = self.model.get_sentence_embedding_dimension()
            self.logger.info(f"Model loaded. Embedding dimension: {self.embedding_dim}")
        except Exception as e:
            self.logger.error(f"Failed to load embedding model: {e}")
            raise EmbeddingError(f"Model loading failed: {e}") from e

    def generate_embeddings(
        self,
        chunks: List[DocumentChunk]
    ) -> List[Embedding]:
        """Generate embeddings for chunks in batches."""

        if not chunks:
            self.logger.warning("No chunks provided for embedding generation")
            return []

        self.logger.info(f"Generating embeddings for {len(chunks)} chunks")

        try:
            # Extract texts
            texts = [chunk.content for chunk in chunks]

            # Generate embeddings in batches
            embeddings_list = self.model.encode(
                texts,
                batch_size=self.batch_size,
                show_progress_bar=True,
                convert_to_numpy=True
            )

            # Create Embedding objects
            embeddings = []
            for chunk, vector in zip(chunks, embeddings_list):
                embedding = Embedding(
                    id=f"emb_{chunk.id}",
                    chunk_id=chunk.id,
                    vector=vector.tolist(),
                    model=self.model_name,
                    dimension=self.embedding_dim
                )
                embeddings.append(embedding)

            self.logger.info(f"Successfully generated {len(embeddings)} embeddings")
            return embeddings

        except Exception as e:
            self.logger.error(f"Embedding generation failed: {e}")
            raise EmbeddingError(f"Failed to generate embeddings: {e}") from e

    def generate_embedding_for_text(self, text: str) -> List[float]:
        """Generate embedding for a single text."""
        try:
            embedding = self.model.encode(text, convert_to_numpy=True)
            return embedding.tolist()
        except Exception as e:
            self.logger.error(f"Single embedding generation failed: {e}")
            raise EmbeddingError(f"Failed to generate embedding: {e}") from e

    def calculate_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        vec1 = np.array(vec1)
        vec2 = np.array(vec2)

        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(dot_product / (norm1 * norm2))
