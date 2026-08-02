from pathlib import Path
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from qdrant_client import QdrantClient

from docmind.api.dependencies import get_ingestion_service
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
from docmind.services.vector_store.qdrant_store import (
    QdrantVectorStore,
)


client = TestClient(app)

FIXTURE_DIR = Path(__file__).parent.parent / "fixtures"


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
def override_ingestion_service() -> None:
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

    app.dependency_overrides[get_ingestion_service] = (
        lambda: ingestion_service
    )

    yield

    app.dependency_overrides.pop(
        get_ingestion_service,
        None,
    )

    qdrant_client.close()

def test_upload_pdf_success() -> None:
    """Uploading a valid PDF should succeed."""

    pdf_path = FIXTURE_DIR / "sample.pdf"

    with pdf_path.open("rb") as file:
        response = client.post(
            "/api/v1/documents",
            files={
                "file": (
                    "sample.pdf",
                    file,
                    "application/pdf",
                )
            },
        )

    assert response.status_code == 200

    data = response.json()

    # Raises ValueError if the document_id is not a valid UUID.
    UUID(data["document_id"])

    assert data["filename"] == "sample.pdf"
    assert data["page_count"] == 3
    assert data["chunk_count"] == 3


def test_upload_non_pdf_returns_400() -> None:
    """Uploading a non-PDF should return HTTP 400."""

    response = client.post(
        "/api/v1/documents",
        files={
            "file": (
                "notes.txt",
                b"hello",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400

    data = response.json()

    assert "detail" in data


def test_upload_corrupted_pdf_returns_422() -> None:
    """Uploading a corrupted PDF should return HTTP 422."""

    pdf_path = FIXTURE_DIR / "corrupted.pdf"

    with pdf_path.open("rb") as file:
        response = client.post(
            "/api/v1/documents",
            files={
                "file": (
                    "corrupted.pdf",
                    file,
                    "application/pdf",
                )
            },
        )

    assert response.status_code == 422

    data = response.json()

    assert "detail" in data