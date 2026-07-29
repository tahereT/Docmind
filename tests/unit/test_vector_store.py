from uuid import uuid4

import pytest
from qdrant_client import QdrantClient

from docmind.domain.models import Chunk
from docmind.services.vector_store.qdrant_store import (
    QdrantVectorStore,
)


@pytest.fixture
def client() -> QdrantClient:
    """Return an in-memory Qdrant client."""
    return QdrantClient(":memory:")


@pytest.fixture
def vector_store(
    client: QdrantClient,
) -> QdrantVectorStore:
    """Return a QdrantVectorStore instance."""
    return QdrantVectorStore(
        client=client,
        collection_name="test_collection",
    )


def make_chunk(
    index: int,
    text: str,
) -> Chunk:
    """Create a test chunk."""

    return Chunk(
        id=str(uuid4()),
        document_id="doc-1",
        file_name="sample.pdf",
        text=text,
        index=index,
        page=1,
    )


def test_collection_is_created(
    client: QdrantClient,
) -> None:
    """The collection should be created automatically."""

    collection_name = "test_collection"

    QdrantVectorStore(
        client=client,
        collection_name=collection_name,
    )

    collections = client.get_collections()

    names = [
        collection.name
        for collection in collections.collections
    ]

    assert collection_name in names


def test_upsert_stores_all_chunks(
    client: QdrantClient,
    vector_store: QdrantVectorStore,
) -> None:
    """All chunks should be inserted."""

    chunks = [
        make_chunk(0, "Chunk one"),
        make_chunk(1, "Chunk two"),
        make_chunk(2, "Chunk three"),
    ]

    embeddings = [
        [0.1] * 384,
        [0.2] * 384,
        [0.3] * 384,
    ]

    vector_store.upsert(
        chunks,
        embeddings,
    )

    count = client.count(
        collection_name="test_collection",
        exact=True,
    )

    assert count.count == 3


def test_upsert_requires_matching_lengths(
    vector_store: QdrantVectorStore,
) -> None:
    """Chunks and embeddings must have the same length."""

    chunks = [
        make_chunk(0, "Chunk one"),
        make_chunk(1, "Chunk two"),
    ]

    embeddings = [
        [0.1] * 384,
    ]

    with pytest.raises(ValueError):
        vector_store.upsert(
            chunks,
            embeddings,
        )


def test_payload_is_saved(
    client: QdrantClient,
    vector_store: QdrantVectorStore,
) -> None:
    """Chunk metadata should be stored in the payload."""

    chunk = make_chunk(
        0,
        "Hello Qdrant",
    )

    embedding = [[0.5] * 384]

    vector_store.upsert(
        [chunk],
        embedding,
    )

    results = client.scroll(
        collection_name="test_collection",
        limit=1,
        with_payload=True,
        with_vectors=False,
    )

    point = results[0][0]

    assert point.payload["document_id"] == chunk.document_id
    assert point.payload["page"] == chunk.page
    assert point.payload["chunk_index"] == chunk.index
    assert point.payload["text"] == chunk.text
    assert point.payload["file_name"] == chunk.file_name