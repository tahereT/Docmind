from dataclasses import dataclass

from docmind.domain.search import SearchResult
from docmind.services.rag_service import RAGService
from tests.fakes import FakeGenerator

@dataclass
class FakeSearchService:
    """SearchService stand-in for RAGService tests."""

    results: list[SearchResult]

    def search(
        self,
        query: str,
        top_k: int = 5,
    ) -> list[SearchResult]:
        return self.results


def make_search_result(
    text: str,
    page: int = 1,
) -> SearchResult:
    return SearchResult(
        document_id="document-123",
        filename="contract.pdf",
        page=page,
        text=text,
        score=0.95,
    )


def test_ask_returns_answer_and_sources() -> None:
    """RAGService should return the generated answer and sources."""

    results = [
        make_search_result(
            "The contract may be terminated with 30 days' notice.",
            page=3,
        ),
        make_search_result(
            "Termination must be submitted in writing.",
            page=4,
        ),
    ]

    search_service = FakeSearchService(results=results)

    generator = FakeGenerator(
        response="The contract requires 30 days' notice."
    )

    service = RAGService(
        search_service=search_service,
        generator=generator,
    )

    response = service.ask(
        question="What is the termination notice period?"
    )

    assert response.answer == "The contract requires 30 days' notice."
    assert response.sources == results

    # The question should appear in the generated prompt.
    assert generator.last_prompt is not None
    assert "What is the termination notice period?" in generator.last_prompt

    # Retrieved chunks should appear in the generated prompt.
    assert (
        "The contract may be terminated with 30 days' notice."
        in generator.last_prompt
    )
    assert (
        "Termination must be submitted in writing."
        in generator.last_prompt
    )

    # The grounding system prompt should be passed to the generator.
    assert generator.last_system is not None
    assert "ONLY" in generator.last_system


def test_ask_with_no_results_does_not_call_generator() -> None:
    """RAGService should skip generation when no sources are found."""

    search_service = FakeSearchService(results=[])
    generator = FakeGenerator()

    service = RAGService(
        search_service=search_service,
        generator=generator,
    )

    response = service.ask(
        question="What is the termination notice period?"
    )

    assert response.answer == (
        "I couldn't find any relevant information "
        "in the uploaded documents."
    )

    assert response.sources == []

    # Generator.generate() should not have been called.
    assert generator.last_prompt is None
    assert generator.last_system is None