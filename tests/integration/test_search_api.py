from pathlib import Path

from fastapi.testclient import TestClient

from docmind.api.main import app

client = TestClient(app)

FIXTURE_DIR = Path(__file__).parent.parent / "fixtures"

def test_search_empty_collection_returns_empty_results() -> None:
    """Searching an empty collection should return an empty result list."""

    response = client.post(
        "/api/v1/search",
        json={
            "query": "machine learning",
            "top_k": 5,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["results"] == []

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

def test_search_invalid_top_k_returns_422() -> None:
    """top_k must be at least one."""

    response = client.post(
        "/api/v1/search",
        json={
            "query": "cats",
            "top_k": 0,
        },
    )

    assert response.status_code == 422

def test_search_negative_top_k_returns_422() -> None:
    """Negative top_k should be rejected."""

    response = client.post(
        "/api/v1/search",
        json={
            "query": "cats",
            "top_k": -5,
        },
    )

    assert response.status_code == 422

def test_search_top_k_larger_than_available() -> None:
    """Search should return all available results if top_k is larger."""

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
            "query": "page",
            "top_k": 10,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["results"]) == 3

def test_search_whitespace_query_returns_422() -> None:
    """Whitespace-only queries should be rejected."""

    response = client.post(
        "/api/v1/search",
        json={
            "query": "     ",
            "top_k": 5,
        },
    )

    assert response.status_code == 422

def test_search_empty_query_returns_422() -> None:
    """Empty search queries should be rejected."""

    response = client.post(
        "/api/v1/search",
        json={
            "query": "",
            "top_k": 5,
        },
    )

    assert response.status_code == 422