from collections.abc import Generator as IteratorGenerator

import pytest
from fastapi.testclient import TestClient

from docmind.api.dependencies import get_rag_service
from docmind.api.main import app
from docmind.domain.search import SearchResult
from docmind.services.generation.base import Generator
from docmind.services.rag_service import RAGService
from docmind.core.exceptions import (
    LLMAuthenticationError,
    LLMRateLimitError,
)
from tests.fakes import FakeGenerator


client = TestClient(app)


class FakeSearchService:
    """SearchService stand-in for integration tests."""

    def __init__(self, results: list[SearchResult]) -> None:
        self.results = results
        self.last_query: str | None = None
        self.last_top_k: int | None = None

    def search(
        self,
        query: str,
        top_k: int = 5,
    ) -> list[SearchResult]:
        self.last_query = query
        self.last_top_k = top_k
        return self.results


class ErrorGenerator(Generator):
    """Generator stand-in that raises a specific error."""

    def __init__(self, error: Exception) -> None:
        self.error = error

    def generate(
        self,
        prompt: str,
        system: str | None = None,
    ) -> str:
        raise self.error


@pytest.fixture(autouse=True)
def clear_dependency_overrides() -> IteratorGenerator[None, None, None]:
    """Clear FastAPI dependency overrides after every test."""

    yield
    app.dependency_overrides.clear()


def create_rag_service(
    search_service: FakeSearchService,
    generator: Generator,
) -> RAGService:
    """Create a RAGService for integration tests."""

    return RAGService(
        search_service=search_service,
        generator=generator,
    )


def override_rag_service(rag_service: RAGService) -> None:
    """Inject a test-only RAG service into the API dependency graph."""

    app.dependency_overrides[get_rag_service] = lambda: rag_service


def test_ask_happy_path() -> None:
    """A valid question should return an answer and its sources."""

    search_results = [
        SearchResult(
            document_id="document-123",
            filename="sample.pdf",
            page=2,
            text="The contract can be terminated with 30 days notice.",
            score=0.94,
        )
    ]

    search_service = FakeSearchService(search_results)

    generator = FakeGenerator(
        response="The contract requires 30 days notice."
    )

    rag_service = create_rag_service(
        search_service=search_service,
        generator=generator,
    )

    override_rag_service(rag_service)

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "How much notice is required to terminate the contract?",
            "top_k": 5,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["answer"] == "The contract requires 30 days notice."

    assert data["sources"] == [
        {
            "document_id": "document-123",
            "filename": "sample.pdf",
            "page": 2,
            "text": "The contract can be terminated with 30 days notice.",
            "score": 0.94,
        }
    ]

    assert search_service.last_query == (
        "How much notice is required to terminate the contract?"
    )
    assert search_service.last_top_k == 5


def test_ask_empty_question_returns_422() -> None:
    """An empty question should be rejected by request validation."""

    override_rag_service(
        create_rag_service(FakeSearchService([]), FakeGenerator())
    )

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "",
            "top_k": 5,
        },
    )

    assert response.status_code == 422


def test_ask_whitespace_question_returns_422() -> None:
    """A whitespace-only question should be rejected."""

    override_rag_service(
        create_rag_service(FakeSearchService([]), FakeGenerator())
    )

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "   ",
            "top_k": 5,
        },
    )

    assert response.status_code == 422


def test_ask_llm_authentication_error_returns_502() -> None:
    """An LLM authentication failure should return HTTP 502."""

    search_results = [
        SearchResult(
            document_id="document-123",
            filename="sample.pdf",
            page=1,
            text="Some document content.",
            score=0.95,
        )
    ]

    search_service = FakeSearchService(search_results)

    generator = ErrorGenerator(
        LLMAuthenticationError(
            "LLM provider authentication failed"
        )
    )

    rag_service = create_rag_service(
        search_service=search_service,
        generator=generator,
    )

    override_rag_service(rag_service)

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "What is this document about?",
            "top_k": 5,
        },
    )

    assert response.status_code == 502

    data = response.json()

    assert data["detail"] == "LLM provider authentication failed"


def test_ask_llm_rate_limit_error_returns_429() -> None:
    """An LLM rate-limit failure should return HTTP 429."""

    search_results = [
        SearchResult(
            document_id="document-123",
            filename="sample.pdf",
            page=1,
            text="Some document content.",
            score=0.95,
        )
    ]

    search_service = FakeSearchService(search_results)

    generator = ErrorGenerator(
        LLMRateLimitError(
            "LLM provider rate limit exceeded"
        )
    )

    rag_service = create_rag_service(
        search_service=search_service,
        generator=generator,
    )

    override_rag_service(rag_service)

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "What is this document about?",
            "top_k": 5,
        },
    )

    assert response.status_code == 429

    data = response.json()

    assert data["detail"] == "LLM provider rate limit exceeded"
