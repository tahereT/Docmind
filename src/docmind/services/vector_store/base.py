from abc import ABC, abstractmethod

from docmind.domain.models import Chunk
from docmind.domain.search import SearchResult


class VectorStore(ABC):
    """Interface for vector databases."""

    @abstractmethod
    def upsert(
        self,
        chunks: list[Chunk],
        embeddings: list[list[float]],
    ) -> None:
        """Insert or update chunk embeddings."""
        pass

    @abstractmethod
    def search(
        self,
        query_embedding: list[float],
        top_k: int,
    ) -> list[SearchResult]:
        """Return the most similar chunks."""
        pass