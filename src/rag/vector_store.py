"""
Vector store for RAG.
Uses FAISS for similarity search with metadata storage.
"""

import os
import json
from typing import List, Dict, Tuple, Any
from pathlib import Path
from .embeddings import EmbeddingsManager, LocalEmbeddings


class VectorStore:
    """FAISS-based vector store with metadata."""

    def __init__(
        self,
        embeddings_manager,
        store_path: str = "./data/vector_store",
    ):
        """
        Initialize vector store.

        Args:
            embeddings_manager: EmbeddingsManager or LocalEmbeddings instance
            store_path: Path to store index and metadata
        """
        try:
            import faiss
            self.faiss = faiss
        except ImportError:
            raise ImportError(
                "faiss-cpu is required. Install with: pip install faiss-cpu"
            )

        self.embeddings_manager = embeddings_manager
        self.store_path = Path(store_path)
        self.store_path.mkdir(parents=True, exist_ok=True)

        self.index = None
        self.metadata_store = []
        self.index_path = self.store_path / "index.faiss"
        self.metadata_path = self.store_path / "metadata.json"

        self._load_or_create_index()

    def _load_or_create_index(self):
        """Load existing index or create a new one."""
        if self.index_path.exists() and self.metadata_path.exists():
            self._load_index()
        else:
            self._create_new_index()

    def _create_new_index(self):
        """Create a new FAISS index."""
        dimension = self.embeddings_manager.get_embedding_dimension()
        self.index = self.faiss.IndexFlatL2(dimension)
        self.metadata_store = []
        print(f"✓ Created new FAISS index with dimension {dimension}")

    def _load_index(self):
        """Load existing FAISS index and metadata."""
        try:
            self.index = self.faiss.read_index(str(self.index_path))

            with open(self.metadata_path, "r", encoding="utf-8") as f:
                self.metadata_store = json.load(f)

            print(
                f"✓ Loaded FAISS index with {self.index.ntotal} vectors "
                f"and {len(self.metadata_store)} metadata entries"
            )
        except Exception as e:
            raise RuntimeError(f"Error loading index: {e}")

    def add_texts(
        self,
        texts: List[str],
        metadata_list: List[Dict[str, Any]] = None,
    ) -> None:
        """
        Add texts to the vector store.

        Args:
            texts: List of texts to add
            metadata_list: Optional metadata for each text
        """
        if not texts:
            return

        # Generate embeddings
        print(f"Embedding {len(texts)} texts...")
        embeddings = self.embeddings_manager.embed_texts(texts)

        # Convert to numpy array
        import numpy as np
        embeddings_array = np.array(embeddings).astype("float32")

        # Add to FAISS
        self.index.add(embeddings_array)

        # Store metadata
        if metadata_list is None:
            metadata_list = [{} for _ in texts]

        for i, (text, metadata) in enumerate(zip(texts, metadata_list)):
            entry = {
                "id": len(self.metadata_store) + i,
                "text": text,
                "metadata": metadata,
            }
            self.metadata_store.append(entry)

        # Save index
        self._save_index()
        print(f"✓ Added {len(texts)} texts to vector store")

    def search(
        self,
        query: str,
        k: int = 5,
        threshold: float = 0.0,
    ) -> List[Dict[str, Any]]:
        """
        Search for similar texts.

        Args:
            query: Query text
            k: Number of results
            threshold: Maximum distance (L2) to consider

        Returns:
            List of dicts with text, metadata, and distance
        """
        if self.index.ntotal == 0:
            return []

        # Embed query
        query_embedding = self.embeddings_manager.embed_query(query)

        # Convert to numpy
        import numpy as np
        query_array = np.array([query_embedding]).astype("float32")

        # Search
        distances, indices = self.index.search(query_array, k)

        # Format results
        results = []
        for distance, idx in zip(distances[0], indices[0]):
            if distance <= threshold or threshold == 0.0:
                metadata_entry = self.metadata_store[idx]
                results.append({
                    "text": metadata_entry["text"],
                    "metadata": metadata_entry["metadata"],
                    "distance": float(distance),
                    "similarity": 1.0 / (1.0 + float(distance)),  # Convert to similarity score
                })

        return results

    def search_with_scores(
        self,
        query: str,
        k: int = 5,
    ) -> List[Tuple[str, float]]:
        """
        Search and return (text, similarity_score) tuples.

        Args:
            query: Query text
            k: Number of results

        Returns:
            List of (text, similarity_score) tuples
        """
        results = self.search(query, k)
        return [(r["text"], r["similarity"]) for r in results]

    def delete_all(self) -> None:
        """Delete all vectors and metadata."""
        self._create_new_index()
        self._save_index()
        print("✓ Vector store cleared")

    def get_stats(self) -> Dict[str, Any]:
        """Get vector store statistics."""
        return {
            "total_vectors": self.index.ntotal,
            "dimension": self.index.d,
            "total_texts": len(self.metadata_store),
            "store_path": str(self.store_path),
        }

    def _save_index(self) -> None:
        """Save index and metadata to disk."""
        try:
            self.faiss.write_index(self.index, str(self.index_path))

            with open(self.metadata_path, "w", encoding="utf-8") as f:
                json.dump(self.metadata_store, f, ensure_ascii=False, indent=2)

        except Exception as e:
            raise RuntimeError(f"Error saving index: {e}")


class RAGPipeline:
    """Complete RAG pipeline: indexing + retrieval."""

    def __init__(
        self,
        embeddings_manager=None,
        store_path: str = "./data/vector_store",
    ):
        """
        Initialize RAG pipeline.

        Args:
            embeddings_manager: EmbeddingsManager or LocalEmbeddings
            store_path: Path to vector store
        """
        if embeddings_manager is None:
            from .embeddings import get_embeddings_manager
            embeddings_manager = get_embeddings_manager()

        self.embeddings_manager = embeddings_manager
        self.vector_store = VectorStore(embeddings_manager, store_path)

    def index_documents(
        self,
        chunks: List,  # List of TextChunk objects
    ) -> None:
        """
        Index text chunks into vector store.

        Args:
            chunks: List of TextChunk objects
        """
        texts = [chunk.content for chunk in chunks]
        metadata_list = [
            {
                "source": chunk.source,
                "chunk_id": chunk.chunk_id,
                "start_char": chunk.start_char,
                "end_char": chunk.end_char,
                **chunk.metadata,
            }
            for chunk in chunks
        ]

        self.vector_store.add_texts(texts, metadata_list)
        print(f"✓ Indexed {len(chunks)} chunks into RAG")

    def retrieve(
        self,
        query: str,
        k: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant chunks for a query.

        Args:
            query: Query text
            k: Number of results

        Returns:
            List of relevant chunks with metadata
        """
        return self.vector_store.search(query, k)

    def retrieve_texts(
        self,
        query: str,
        k: int = 5,
    ) -> List[str]:
        """
        Retrieve just the texts (no metadata).

        Args:
            query: Query text
            k: Number of results

        Returns:
            List of relevant texts
        """
        results = self.retrieve(query, k)
        return [r["text"] for r in results]

    def get_stats(self) -> Dict[str, Any]:
        """Get RAG pipeline statistics."""
        return self.vector_store.get_stats()
