from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from docmind.core.exceptions import (
    InvalidDocumentError,
    LLMAuthenticationError,
    LLMRateLimitError,
    UnsupportedDocumentError,
)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(UnsupportedDocumentError)
    async def unsupported_document_handler(
        request: Request,
        exc: UnsupportedDocumentError,
    ):
        return JSONResponse(
            status_code=400,
            content={"detail": str(exc)},
        )

    @app.exception_handler(InvalidDocumentError)
    async def invalid_document_handler(
        request: Request,
        exc: InvalidDocumentError,
    ):
        return JSONResponse(
            status_code=422,
            content={"detail": str(exc)},
        )

    @app.exception_handler(FileNotFoundError)
    async def file_not_found_handler(
        request: Request,
        exc: FileNotFoundError,
    ):
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )

    @app.exception_handler(LLMAuthenticationError)
    async def llm_authentication_handler(
        request: Request,
        exc: LLMAuthenticationError,
    ):
        return JSONResponse(
            status_code=502,
            content={"detail": "LLM provider authentication failed"},
        )

    @app.exception_handler(LLMRateLimitError)
    async def llm_rate_limit_handler(
        request: Request,
        exc: LLMRateLimitError,
    ):
        return JSONResponse(
            status_code=429,
            content={"detail": "LLM provider rate limit exceeded"},
        )