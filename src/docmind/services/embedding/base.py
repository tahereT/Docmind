from abc import ABC, abstractmethod
from typing import TypeAlias

Embedding: TypeAlias = list[float]
Embeddings: TypeAlias = list[Embedding]


class Embedder(ABC):
    """Interface for text embedding models."""

    @abstractmethod
    def embed(
        self,
        texts: list[str],
    ) -> Embeddings:
        """Generate embeddings for multiple texts."""
        pass