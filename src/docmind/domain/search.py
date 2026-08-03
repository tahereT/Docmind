from dataclasses import dataclass


@dataclass(slots=True)
class SearchResult:
    """One semantic search result."""

    document_id: str
    filename: str
    page: int
    text: str
    score: float