from pydantic import BaseModel


class DocumentResponse(BaseModel):
    """Response returned after a document is ingested."""

    document_id: str
    filename: str
    page_count: int
    chunk_count: int
    preview: str | None = None