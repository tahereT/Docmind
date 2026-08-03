from docmind.domain.search import SearchResult
from docmind.services.embedding.base import Embedder
from docmind.services.vector_store.base import VectorStore


class SearchService:
    """Coordinates semantic search."""

    def __init__(
        self,
        embedder: Embedder,
        vector_store: VectorStore,
    ) -> None:
        self.embedder = embedder
        self.vector_store = vector_store

    def search(
        self,
        query: str,
        top_k: int = 5,
    ) -> list[SearchResult]:
        """Embed the query and retrieve similar chunks."""

        embedding = self.embedder.embed([query])[0]

        return self.vector_store.search(
            query_embedding=embedding,
            top_k=top_k,
        )