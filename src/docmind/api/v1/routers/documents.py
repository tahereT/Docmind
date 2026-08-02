from pathlib import Path
from uuid import uuid4

import structlog
from fastapi import APIRouter, Depends, UploadFile

from docmind.api.schemas.document import DocumentResponse
from docmind.api.dependencies import get_ingestion_service
from docmind.core.config import settings
from docmind.core.exceptions import UnsupportedDocumentError
from docmind.infrastructure.storage.local_storage import LocalStorage
from docmind.services.ingestion_service import IngestionService

logger = structlog.get_logger(__name__)

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


@router.post(
    "",
    response_model=DocumentResponse,
)
async def upload_document(
    file: UploadFile,
    ingestion_service: IngestionService = Depends(
        get_ingestion_service,
    ),
) -> DocumentResponse:
    """Upload and ingest a PDF document."""

    filename = file.filename or ""

    # Validate extension.
    if Path(filename).suffix.lower() != ".pdf":
        raise UnsupportedDocumentError(
            "Only PDF files are supported."
        )

    # Validate content type.
    if file.content_type != "application/pdf":
        raise UnsupportedDocumentError(
            "Only PDF files are supported."
        )

    # Validate file size.
    content = await file.read()

    max_size_bytes = (
        settings.max_upload_size_mb * 1024 * 1024
    )

    if len(content) > max_size_bytes:
        raise UnsupportedDocumentError(
            f"File exceeds the maximum allowed size of "
            f"{settings.max_upload_size_mb} MB."
        )

    # Reset the upload stream so LocalStorage can read it.
    await file.seek(0)

    # Generate the application-level document ID.
    document_id = str(uuid4())

    logger.info(
        "upload_received",
        document_id=document_id,
        filename=filename,
    )

    # Save the original upload using the generated ID.
    storage = LocalStorage(
        Path(settings.upload_directory),
    )

    saved_path = storage.save(
        upload=file,
        document_id=document_id,
    )

    # Extract → chunk → embed → store.
    document, chunks = ingestion_service.ingest(
        file_path=saved_path,
        document_id=document_id,
        file_name=filename,
    )

    logger.info(
        "ingestion_completed",
        document_id=document.id,
        filename=document.filename,
        page_count=len(document.pages),
        chunk_count=len(chunks),
    )

    return DocumentResponse(
        document_id=document.id,
        filename=document.filename,
        page_count=len(document.pages),
        chunk_count=len(chunks),
        preview=chunks[0].text if chunks else None,
    )