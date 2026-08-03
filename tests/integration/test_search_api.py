from pathlib import Path

from fastapi.testclient import TestClient

from docmind.api.main import app

client = TestClient(app)

FIXTURE_DIR = Path(__file__).parent.parent / "fixtures"

def test_upload_then_search_returns_relevant_chunk() -> None:
    """Uploading a PDF should make it searchable."""

    pdf_path = FIXTURE_DIR / "sample.pdf"

    with pdf_path.open("rb") as file:
        upload = client.post(
            "/api/v1/documents",
            files={
                "file": (
                    "sample.pdf",
                    file,
                    "application/pdf",
                )
            },
        )

    assert upload.status_code == 200

    response = client.post(
        "/api/v1/search",
        json={
            "query": "page 2",
            "top_k": 3,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["results"]) > 0

    first = data["results"][0]

    assert first["page"] == 2
    assert "Hello from page 2" in first["text"]
    assert first["filename"] == "sample.pdf"

def test_search_respects_top_k() -> None:
    """Search should not return more than top_k results."""

    pdf_path = FIXTURE_DIR / "sample.pdf"

    with pdf_path.open("rb") as file:
        client.post(
            "/api/v1/documents",
            files={
                "file": (
                    "sample.pdf",
                    file,
                    "application/pdf",
                )
            },
        )

    response = client.post(
        "/api/v1/search",
        json={
            "query": "page",
            "top_k": 1,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["results"]) == 1