from __future__ import annotations

from uuid import uuid4

import structlog
from fastapi import Request


logger = structlog.get_logger()


async def request_id_middleware(
    request: Request,
    call_next,
):
    """
    Bind a request ID to all log lines for one request.
    """

    request_id = request.headers.get(
        "X-Request-ID",
        str(uuid4()),
    )

    structlog.contextvars.clear_contextvars()

    structlog.contextvars.bind_contextvars(
        request_id=request_id,
    )

    logger.info(
        "request_started",
        method=request.method,
        path=request.url.path,
    )

    try:
        response = await call_next(request)

    finally:
        structlog.contextvars.clear_contextvars()

    response.headers["X-Request-ID"] = request_id

    return response