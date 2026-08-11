from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from qdrant_client import QdrantClient

from docmind.api.exceptions import register_exception_handlers
from docmind.api.v1.routers.documents import router as documents_router
from docmind.api.v1.routers.health import router as health_router
from docmind.api.v1.routers.search import router as search_router
from docmind.api.v1.routers import ask as ask_router
from docmind.core.config import settings
from docmind.core.logging import configure_logging
from docmind.core.middleware import request_id_middleware
from docmind.services.chunking.recursive_chunker import RecursiveCharacterChunker
from docmind.services.embedding.sentence_transformer import (
    SentenceTransformerEmbedder,
)
from docmind.services.extraction.pdf_extractor import PyMuPDFExtractor
from docmind.services.ingestion_service import IngestionService
from docmind.services.vector_store.qdrant_store import QdrantVectorStore
from docmind.services.search_service import SearchService
from docmind.services.rag_service import RAGService
from docmind.services.generation.anthropic_generator import AnthropicGenerator

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    logger.info("application_started")

    extractor = PyMuPDFExtractor()

    chunker = RecursiveCharacterChunker(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )

    embedder = SentenceTransformerEmbedder(
        model_name=settings.embedding_model,
    )

    qdrant_client = QdrantClient(
        url=settings.qdrant_url,
    )

    vector_store = QdrantVectorStore(
        client=qdrant_client,
        collection_name=settings.qdrant_collection_name,
    )

    ingestion_service = IngestionService(
        extractor=extractor,
        chunker=chunker,
        embedder=embedder,
        vector_store=vector_store,
    )

    search_service = SearchService(
        embedder=embedder,
        vector_store=vector_store,
    )

    generator = AnthropicGenerator(
        api_key=settings.anthropic_api_key,
        model=settings.generation_model,
    )

    rag_service = RAGService(
        search_service=search_service,
        generator=generator,
    )

    app.state.rag_service = rag_service
    app.state.ingestion_service = ingestion_service
    app.state.vector_store = vector_store
    app.state.qdrant_client = qdrant_client
    app.state.search_service = search_service

    yield

    logger.info("application_stopped")
    qdrant_client.close()


app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan,
)

register_exception_handlers(app)

app.middleware("http")(request_id_middleware)

app.include_router(
    health_router,
    prefix="/api/v1",
)

app.include_router(
    documents_router,
    prefix="/api/v1",
)

app.include_router(
    search_router,
    prefix="/api/v1",
)

app.include_router(
    ask_router.router,
    prefix="/api/v1",
)