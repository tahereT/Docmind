from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str
    top_k: int = Field(default=5, ge=1)


class SearchResultResponse(BaseModel):
    document_id: str
    filename: str
    page: int
    text: str
    score: float


class SearchResponse(BaseModel):
    results: list[SearchResultResponse]