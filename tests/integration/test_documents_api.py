from pathlib import Path
from uuid import UUID

from fastapi.testclient import TestClient

from docmind.api.main import app

client = TestClient(app)

FIXTURE_DIR = Path(__file__).parent.parent / "fixtures"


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