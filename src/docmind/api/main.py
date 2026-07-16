from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI

from docmind.core.logging import configure_logging
from docmind.core.config import settings

logger = structlog.get_logger()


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


@app.get("/health")
def health():
    logger.info("health_check_called")
    return {"status": "ok"}