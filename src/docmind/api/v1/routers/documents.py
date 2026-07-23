from uuid import uuid4
from pathlib import Path
from docmind.api.exceptions import UnsupportedDocumentError
from docmind.core.config import settings
import structlog

from fastapi import APIRouter, UploadFile

from docmind.api.schemas.document import DocumentResponse
from docmind.infrastructure.storage.local_storage import LocalStorage
from docmind.services.extraction.pdf_extractor import PyMuPDFExtractor
from docmind.services.chunking.recursive_chunker import RecursiveCharacterChunker
from docmind.services.ingestion_service import IngestionService

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)

logger = structlog.get_logger(__name__)

@router.post(
    "",
    response_model=DocumentResponse,
)
async def upload_document(
    file: UploadFile,
) -> DocumentResponse:
    """
    Upload and ingest a PDF document.
    """

    # TODO:
    # validate file
    # save file
    # ingest
    # return DTO

    # validation
    filename = file.filename or ""

    if Path(filename).suffix.lower() != ".pdf":
        raise UnsupportedDocumentError(
            "Only PDF files are supported."
        )
    
    if file.content_type != "application/pdf":
        raise UnsupportedDocumentError(
            "Invalid content type."
        )
    
    content = await file.read()

    if len(content) > settings.max_upload_size_mb * 1024 * 1024:
        raise UnsupportedDocumentError(
            "File exceeds maximum size."
        )

    file.file.seek(0)

    # generate uuid
    document_id = str(uuid4())

    logger.info(
        "upload_received",
        document_id=document_id,
        filename=file.filename,
    )

    # save file
    storage = LocalStorage(Path(settings.upload_directory))

    saved_path = storage.save(
        file,
        document_id,
    )

    # Ingestion

    extractor = PyMuPDFExtractor()

    chunker = RecursiveCharacterChunker(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )

    ingestion = IngestionService(
        extractor,
        chunker,
    )

    document, chunks = ingestion.ingest(
        saved_path,
        document_id,
        file_name=file.filename or "unknown.pdf"
    )

    # Logging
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