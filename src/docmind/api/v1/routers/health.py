from fastapi import APIRouter
import structlog

logger = structlog.get_logger(__name__)

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health() -> dict[str, str]:
    logger.info("health_check_called")

    return {"status": "ok"}