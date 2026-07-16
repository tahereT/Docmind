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
    document_id: str
    text: str
    index: int
    page: int