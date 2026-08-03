from pathlib import Path

import pytest
from qdrant_client import QdrantClient

from docmind.api.dependencies import get_ingestion_service, get_search_service
from docmind.api.main import app
from docmind.core.config import settings
from docmind.services.chunking.recursive_chunker import (
    RecursiveCharacterChunker,
)
from docmind.services.embedding.sentence_transformer import (
    SentenceTransformerEmbedder,
)
from docmind.services.extraction.pdf_extractor import PyMuPDFExtractor
from docmind.services.ingestion_service import IngestionService
from docmind.services.search_service import SearchService
from docmind.services.vector_store.qdrant_store import QdrantVectorStore


@pytest.fixture(autouse=True)
def isolate_upload_directory(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Use a temporary upload directory for every integration test."""

    monkeypatch.setattr(
        settings,
        "upload_directory",
        str(tmp_path),
    )


@pytest.fixture(autouse=True)
def override_services():
    """
    Use an in-memory Qdrant store for every integration test.

    Ingestion and search share the same embedder/vector_store instances,
    so a document uploaded in a test is actually searchable in that same
    test -- two independent in-memory stores would never see each other.
    """

    qdrant_client = QdrantClient(":memory:")

    vector_store = QdrantVectorStore(
        client=qdrant_client,
        collection_name="test_documents",
    )

    extractor = PyMuPDFExtractor()

    chunker = RecursiveCharacterChunker(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )

    embedder = SentenceTransformerEmbedder(
        model_name=settings.embedding_model,
    )

    ingestion_service = IngestionService(
        extractor=extractor,
        chunker=chunker,
        embedder=embedder,
        vector_store=vector_store,
    )

    search_service = SearchService(
        embedder=embedder,
        vector_store=vector_store,
    )

    app.dependency_overrides[get_ingestion_service] = (
        lambda: ingestion_service
    )
    app.dependency_overrides[get_search_service] = (
        lambda: search_service
    )

    yield

    app.dependency_overrides.pop(get_ingestion_service, None)
    app.dependency_overrides.pop(get_search_service, None)

    qdrant_client.close()
