from dataclasses import dataclass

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