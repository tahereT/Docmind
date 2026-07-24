from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI

from docmind.api.exceptions import register_exception_handlers
from docmind.api.v1.routers.documents import router as documents_router
from docmind.api.v1.routers.health import router as health_router
from docmind.core.config import settings
from docmind.core.logging import configure_logging
from docmind.core.middleware import request_id_middleware


logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()

    logger.info("application_started")

    yield

    logger.info("application_stopped")


app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan,
)
app.middleware("http")(request_id_middleware)

register_exception_handlers(app)

app.include_router(
    health_router,
    prefix="/api/v1",
)

app.include_router(
    documents_router,
    prefix="/api/v1",
)