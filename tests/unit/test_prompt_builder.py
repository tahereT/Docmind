from docmind.services.generation.prompt_builder import PromptBuilder
from docmind.domain.search import SearchResult


def make_result(
    *,
    text: str,
    page: int,
    filename: str = "sample.pdf",
    document_id: str = "doc-1",
    score: float = 0.95,
) -> SearchResult:
    return SearchResult(
        document_id=document_id,
        filename=filename,
        page=page,
        text=text,
        score=score,
    )


def test_question_is_present() -> None:
    """The user's question should appear in the prompt."""

    question = "What is DocMind?"

    prompt = PromptBuilder.build_user_prompt(
        question=question,
        results=[],
    )

    assert question in prompt


def test_all_chunks_are_present() -> None:
    """Every retrieved chunk should appear in the prompt."""

    results = [
        make_result(
            text="DocMind is an AI knowledge assistant.",
            page=1,
        ),
        make_result(
            text="It supports semantic search.",
            page=2,
        ),
    ]

    prompt = PromptBuilder.build_user_prompt(
        question="What does DocMind do?",
        results=results,
    )

    assert "DocMind is an AI knowledge assistant." in prompt
    assert "It supports semantic search." in prompt


def test_sources_are_numbered() -> None:
    """Sources should be numbered for citations."""

    results = [
        make_result(text="First chunk.", page=1),
        make_result(text="Second chunk.", page=2),
    ]

    prompt = PromptBuilder.build_user_prompt(
        question="Example question",
        results=results,
    )

    assert "[1]" in prompt
    assert "[2]" in prompt


def test_document_metadata_is_present() -> None:
    """Filename and page should be included."""

    result = make_result(
        filename="contract.pdf",
        page=7,
        text="Termination requires 30 days notice.",
    )

    prompt = PromptBuilder.build_user_prompt(
        question="Termination?",
        results=[result],
    )

    assert "contract.pdf" in prompt
    assert "Page: 7" in prompt


def test_empty_results_build_valid_prompt() -> None:
    """Prompt generation should work even with no retrieved chunks."""

    question = "Who signed the contract?"

    prompt = PromptBuilder.build_user_prompt(
        question=question,
        results=[],
    )

    assert "Sources" in prompt
    assert "Question" in prompt
    assert question in prompt
    assert "Answer:" in prompt


def test_system_prompt_mentions_grounding() -> None:
    """The system prompt should instruct the model to stay grounded."""

    system_prompt = PromptBuilder.SYSTEM_PROMPT

    assert "ONLY" in system_prompt
    assert "Do not use outside knowledge" in system_prompt
    assert "Never invent facts." in system_prompt
