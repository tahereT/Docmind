from fastapi import Request

from docmind.services.ingestion_service import IngestionService
from docmind.services.vector_store.base import VectorStore


def get_ingestion_service(request: Request) -> IngestionService:
    return request.app.state.ingestion_service


def get_vector_store(request: Request) -> VectorStore:
    return request.app.state.vector_store