from abc import ABC, abstractmethod

from docmind.domain.models import Chunk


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