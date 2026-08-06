from pydantic import BaseModel, Field, field_validator


class SearchRequest(BaseModel):
    query: str
    top_k: int = Field(default=5, ge=1)

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Query cannot be empty.")
        return value


class SearchResultResponse(BaseModel):
    document_id: str
    filename: str
    page: int
    text: str
    score: float


class SearchResponse(BaseModel):
    results: list[SearchResultResponse]