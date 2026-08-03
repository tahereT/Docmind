from fastapi import APIRouter, Depends

from docmind.api.dependencies import get_search_service
from docmind.api.schemas.search import (
    SearchRequest,
    SearchResponse,
    SearchResultResponse,
)
from docmind.services.search_service import SearchService

router = APIRouter(tags=["Search"])


@router.post(
    "/search",
    response_model=SearchResponse,
)
async def search(
    request: SearchRequest,
    search_service: SearchService = Depends(
        get_search_service,
    ),
) -> SearchResponse:

    results = search_service.search(
        query=request.query,
        top_k=request.top_k,
    )

    return SearchResponse(
        results=[
            SearchResultResponse(
                document_id=r.document_id,
                filename=r.filename,
                page=r.page,
                text=r.text,
                score=r.score,
            )
            for r in results
        ]
    )