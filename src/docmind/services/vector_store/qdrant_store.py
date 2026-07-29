from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    PointStruct,
    VectorParams,
)

from docmind.domain.models import Chunk
from docmind.services.vector_store.base import VectorStore


class QdrantVectorStore(VectorStore):
    """Store chunk embeddings in Qdrant."""

    VECTOR_SIZE = 384  # all-MiniLM-L6-v2 output dimension

    def __init__(
        self,
        client: QdrantClient,
        collection_name: str,
    ) -> None:
        self.client = client
        self.collection_name = collection_name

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
                size=self.VECTOR_SIZE,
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
                    "file_name": chunk.file_name,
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