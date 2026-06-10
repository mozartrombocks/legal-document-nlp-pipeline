import logging
from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings as ChromaSettings
from src.models import DocumentChunk, Embedding, SearchResult
from src.config import settings
from src.logger import setup_logger
from src.embeddings.generator import EmbeddingGenerator

logger = setup_logger(__name__)

class SearchError(Exception):
    """Raised when search operations fail."""
    pass

class SemanticSearchEngine:
    """Vector database and semantic search implementation."""

    def __init__(self):
        self.logger = logger
        self.embedding_gen = EmbeddingGenerator()

        # Initialize Chroma client
        self.logger.info(f"Initializing vector store at {settings.vector_db_path}")
        try:
            chroma_settings = ChromaSettings(
                chroma_db_impl="duckdb+parquet",
                persist_directory=settings.vector_db_path,
                anonymized_telemetry=False
            )
            self.client = chromadb.Client(chroma_settings)
            self.collection = self.client.get_or_create_collection(
                name=settings.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            self.logger.info("Vector store initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize vector store: {e}")
            raise SearchError(f"Vector store initialization failed: {e}") from e

    def add_embeddings(
        self,
        embeddings: List[Embedding],
        chunks: Dict[str, DocumentChunk]
    ) -> None:
        """Add embeddings to vector store."""

        if not embeddings:
            self.logger.warning("No embeddings to add")
            return

        self.logger.info(f"Adding {len(embeddings)} embeddings to vector store")

        try:
            ids = []
            embeddings_list = []
            metadatas = []
            documents = []

            for emb in embeddings:
                chunk = chunks.get(emb.chunk_id)
                if not chunk:
                    self.logger.warning(f"Chunk not found for embedding {emb.chunk_id}")
                    continue

                ids.append(emb.id)
                embeddings_list.append(emb.vector)
                documents.append(chunk.content)
                metadatas.append({
                    "chunk_id": chunk.id,
                    "document_id": chunk.document_id,
                    "chunk_index": chunk.chunk_index,
                    "char_start": chunk.char_start,
                    "char_end": chunk.char_end
                })

            self.collection.add(
                ids=ids,
                embeddings=embeddings_list,
                documents=documents,
                metadatas=metadatas
            )

            self.logger.info(f"Successfully added {len(ids)} embeddings")

        except Exception as e:
            self.logger.error(f"Failed to add embeddings: {e}")
            raise SearchError(f"Failed to add embeddings to store: {e}") from e

    def search(
        self,
        query: str,
        top_k: int = 5,
        min_similarity: float = 0.0
    ) -> List[SearchResult]:
        """Semantic search for relevant chunks."""

        self.logger.info(f"Searching for: {query[:100]}...")

        try:
            # Generate query embedding
            query_embedding = self.embedding_gen.generate_embedding_for_text(query)

            # Search vector store
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                include=["documents", "distances", "metadatas"]
            )

            # Convert distances to similarity scores (Chroma returns distances)
            search_results = []
            for doc, distance, metadata in zip(
                results["documents"][0],
                results["distances"][0],
                results["metadatas"][0]
            ):
                # Convert cosine distance to similarity
                similarity = 1 - distance

                if similarity >= min_similarity:
                    search_results.append(SearchResult(
                        chunk_id=metadata.get("chunk_id", ""),
                        document_id=metadata.get("document_id", ""),
                        content=doc,
                        similarity_score=similarity,
                        metadata=metadata
                    ))

            self.logger.info(f"Found {len(search_results)} relevant results")
            return search_results

        except Exception as e:
            self.logger.error(f"Search failed: {e}")
            raise SearchError(f"Search operation failed: {e}") from e

    def delete_document(self, document_id: str) -> None:
        """Delete all embeddings for a document."""
        try:
            # Get all embeddings for document
            results = self.collection.get(
                where={"document_id": {"$eq": document_id}}
            )

            if results["ids"]:
                self.collection.delete(ids=results["ids"])
                self.logger.info(f"Deleted {len(results['ids'])} embeddings for document {document_id}")
        except Exception as e:
            self.logger.error(f"Failed to delete document: {e}")
            raise SearchError(f"Delete failed: {e}") from e

    def get_stats(self) -> Dict:
        """Get vector store statistics."""
        try:
            count = self.collection.count()
            return {
                "collection_name": settings.collection_name,
                "total_embeddings": count,
                "embedding_dimension": self.embedding_gen.embedding_dim
            }
        except Exception as e:
            self.logger.error(f"Failed to get stats: {e}")
            return {}
