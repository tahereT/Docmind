from fastapi import APIRouter, Depends

from docmind.api.dependencies import get_rag_service
from docmind.api.schemas.rag import AskRequest, AskResponse
from docmind.services.rag_service import RAGService

router = APIRouter()


@router.post("/ask", response_model=AskResponse)
async def ask_question(
    request: AskRequest,
    rag_service: RAGService = Depends(get_rag_service),
) -> AskResponse:
    result = rag_service.ask(
        question=request.question,
        top_k=request.top_k,
    )

    return AskResponse(
        answer=result.answer,
        sources=[
            {
                "document_id": source.document_id,
                "filename": source.filename,
                "page": source.page,
                "text": source.text,
                "score": source.score,
            }
            for source in result.sources
        ],
    )