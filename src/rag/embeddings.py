"""
Embeddings handler for CodeFlow Agent.
Uses Cohere API for text vectorization.
"""

from typing import List, Union
import cohere
from src.config import settings


class EmbeddingsManager:
    """Manages text embeddings using Cohere."""

    def __init__(self, api_key: str = None, model: str = None):
        """
        Initialize embeddings manager.

        Args:
            api_key: Cohere API key (default from config)
            model: Model name (default from config)
        """
        self.api_key = api_key or settings.COHERE_API_KEY
        self.model = model or settings.EMBEDDINGS_MODEL

        if not self.api_key:
            raise ValueError(
                "COHERE_API_KEY not set. Set it in .env or pass it directly."
            )

        self.client = cohere.ClientV2(api_key=self.api_key)
        self._embedding_cache = {}

    def embed_text(self, text: str, input_type: str = "search_document") -> List[float]:
        """
        Embed a single text.

        Args:
            text: Text to embed
            input_type: Type of input ("search_document" or "search_query")

        Returns:
            Embedding vector as list of floats
        """
        # Check cache
        cache_key = f"{text[:100]}_{input_type}"
        if cache_key in self._embedding_cache:
            return self._embedding_cache[cache_key]

        try:
            response = self.client.embed(
                texts=[text],
                model=self.model,
                input_type=input_type,
            )

            embedding = response.embeddings[0]

            # Cache result
            self._embedding_cache[cache_key] = embedding

            return embedding

        except Exception as e:
            raise RuntimeError(f"Error embedding text: {e}")

    def embed_texts(
        self,
        texts: List[str],
        input_type: str = "search_document",
        batch_size: int = 100,
    ) -> List[List[float]]:
        """
        Embed multiple texts efficiently.

        Args:
            texts: List of texts to embed
            input_type: Type of input
            batch_size: Batch size for API calls

        Returns:
            List of embedding vectors
        """
        all_embeddings = []

        # Process in batches
        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]

            try:
                response = self.client.embed(
                    texts=batch,
                    model=self.model,
                    input_type=input_type,
                )

                embeddings = response.embeddings
                all_embeddings.extend(embeddings)

                # Cache results
                for text, embedding in zip(batch, embeddings):
                    cache_key = f"{text[:100]}_{input_type}"
                    self._embedding_cache[cache_key] = embedding

            except Exception as e:
                raise RuntimeError(f"Error embedding batch: {e}")

        return all_embeddings

    def embed_query(self, query: str) -> List[float]:
        """
        Embed a query (uses search_query input type).

        Args:
            query: Query text

        Returns:
            Query embedding vector
        """
        return self.embed_text(query, input_type="search_query")

    def embed_document(self, document: str) -> List[float]:
        """
        Embed a document (uses search_document input type).

        Args:
            document: Document text

        Returns:
            Document embedding vector
        """
        return self.embed_text(document, input_type="search_document")

    def get_embedding_dimension(self) -> int:
        """Get dimension of embeddings."""
        # Cohere embed-english-v3.0 has 1024 dimensions
        test_embedding = self.embed_text("test")
        return len(test_embedding)

    def clear_cache(self):
        """Clear embedding cache."""
        self._embedding_cache.clear()

    def get_cache_stats(self) -> dict:
        """Get cache statistics."""
        return {
            "cached_embeddings": len(self._embedding_cache),
            "cache_size_kb": len(str(self._embedding_cache)) // 1024,
        }


class LocalEmbeddings:
    """Alternative local embeddings using sentence-transformers (fallback)."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize local embeddings.

        Args:
            model_name: Model name from HuggingFace
        """
        try:
            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer(model_name)
            self.model_name = model_name
        except ImportError:
            raise ImportError(
                "sentence-transformers is required. Install with: pip install sentence-transformers"
            )

    def embed_text(self, text: str) -> List[float]:
        """Embed single text."""
        embedding = self.model.encode(text, convert_to_tensor=False)
        return embedding.tolist()

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Embed multiple texts."""
        embeddings = self.model.encode(texts, convert_to_tensor=False)
        return [e.tolist() for e in embeddings]

    def embed_query(self, query: str) -> List[float]:
        """Embed query."""
        return self.embed_text(query)

    def get_embedding_dimension(self) -> int:
        """Get embedding dimension."""
        test_embedding = self.embed_text("test")
        return len(test_embedding)


def get_embeddings_manager() -> Union[EmbeddingsManager, LocalEmbeddings]:
    """
    Get embeddings manager (Cohere or local fallback).

    Returns:
        EmbeddingsManager if API key available, otherwise LocalEmbeddings
    """
    try:
        if settings.COHERE_API_KEY:
            return EmbeddingsManager()
    except Exception:
        pass

    print("⚠️  Cohere API key not available, using local embeddings")
    return LocalEmbeddings()
