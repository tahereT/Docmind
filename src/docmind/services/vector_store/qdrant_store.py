from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    PointStruct,
    VectorParams,
)

from docmind.domain.models import Chunk
from docmind.services.vector_store.base import VectorStore
from docmind.domain.search import SearchResult


class QdrantVectorStore(VectorStore):
    """Store chunk embeddings in Qdrant."""

    def __init__(
        self,
        client: QdrantClient,
        collection_name: str,
        vector_size: int = 384,
    ) -> None:
        self.client = client
        self.collection_name = collection_name
        self.vector_size = vector_size

        self._ensure_collection()

    def _ensure_collection(self) -> None:
        """Create the collection if it does not already exist."""

        collections = self.client.get_collections()

        if any(
            collection.name == self.collection_name
            for collection in collections.collections
        ):
            return

        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(
                size=self.vector_size,
                distance=Distance.COSINE,
            ),
        )

    def upsert(
        self,
        chunks: list[Chunk],
        embeddings: list[list[float]],
    ) -> None:
        """Insert or update chunk embeddings."""

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks and embeddings must match."
            )

        points = [
            PointStruct(
                id=chunk.id,
                vector=embedding,
                payload={
                    "document_id": chunk.document_id,
                    "filename": chunk.filename,
                    "page": chunk.page,
                    "chunk_index": chunk.index,
                    "text": chunk.text,
                },
            )
            for chunk, embedding in zip(chunks, embeddings)
        ]

        self.client.upsert(
            collection_name=self.collection_name,
            points=points,
        )

    def search(
        self,
        query_embedding: list[float],
        top_k: int,
    ) -> list[SearchResult]:
        """Search for the most similar chunks."""

        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_embedding,
            limit=top_k,
        ).points

        return [
            SearchResult(
                document_id=point.payload["document_id"],
                filename=point.payload["filename"],
                page=point.payload["page"],
                text=point.payload["text"],
                score=point.score,
            )
            for point in results
        ]