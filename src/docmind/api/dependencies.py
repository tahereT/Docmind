from fastapi import Request

from docmind.services.ingestion_service import IngestionService
from docmind.services.vector_store.base import VectorStore
from docmind.services.search_service import SearchService
from docmind.services.rag_service import RAGService


def get_ingestion_service(request: Request) -> IngestionService:
    return request.app.state.ingestion_service


def get_vector_store(request: Request) -> VectorStore:
    return request.app.state.vector_store

def get_search_service(
        request: Request,
    ) -> SearchService:
        return request.app.state.search_service

def get_rag_service(request: Request) -> RAGService:
    return request.app.state.rag_service