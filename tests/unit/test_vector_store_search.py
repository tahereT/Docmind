from uuid import uuid4

from qdrant_client import QdrantClient

from docmind.domain.models import Chunk
from docmind.services.vector_store.qdrant_store import (
    QdrantVectorStore,
)


def test_search_returns_most_similar_chunk() -> None:
    """Searching should return the closest chunk first."""

    client = QdrantClient(":memory:")

    store = QdrantVectorStore(
        client=client,
        collection_name="test_collection",
        vector_size=3,
    )

    chunks = [
        Chunk(
            id=str(uuid4()),
            document_id="doc1",
            filename="animals.pdf",
            page=1,
            index=0,
            text="Cats are wonderful pets.",
        ),
        Chunk(
            id=str(uuid4()),
            document_id="doc1",
            filename="animals.pdf",
            page=2,
            index=1,
            text="Dogs enjoy playing outside.",
        ),
        Chunk(
            id=str(uuid4()),
            document_id="doc2",
            filename="science.pdf",
            page=1,
            index=0,
            text="Quantum physics studies matter.",
        ),
    ]

    embeddings = [
        [1.0, 0.0, 0.0],
        [0.7, 0.3, 0.0],
        [0.0, 1.0, 0.0],
    ]

    store.upsert(chunks, embeddings)

    results = store.search(
        query_embedding=[1.0, 0.0, 0.0],
        top_k=3,
    )

    assert len(results) == 3

    assert results[0].text == "Cats are wonderful pets."
    assert results[0].document_id == "doc1"
    assert results[0].filename == "animals.pdf"
    assert results[0].page == 1

    assert results[0].score >= results[1].score

def test_search_empty_collection_returns_empty_list() -> None:
    """Searching an empty collection should return an empty list."""

    client = QdrantClient(":memory:")

    store = QdrantVectorStore(
        client=client,
        collection_name="empty_collection",
        vector_size=3,
    )

    results = store.search(
        query_embedding=[1.0, 0.0, 0.0],
        top_k=5,
    )

    assert results == []