from pydantic import BaseModel, Field, field_validator

from docmind.api.schemas.search import SearchResultResponse


class AskRequest(BaseModel):
    question: str
    top_k: int = Field(default=5, ge=1)

    @field_validator("question")
    @classmethod
    def question_must_not_be_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Question must not be empty")

        return value


class AskResponse(BaseModel):
    answer: str
    sources: list[SearchResultResponse]