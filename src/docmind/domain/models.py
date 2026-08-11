from dataclasses import dataclass
from docmind.domain.search import SearchResult

@dataclass(slots=True)
class Page:
    number: int
    text: str


@dataclass(slots=True)
class Document:
    id: str
    filename: str
    pages: list[Page]


@dataclass(slots=True)
class Chunk:
    id: str
    document_id: str
    filename: str
    text: str
    index: int
    page: int

@dataclass(slots=True)
class RAGResponse:
    answer: str
    sources: list[SearchResult]