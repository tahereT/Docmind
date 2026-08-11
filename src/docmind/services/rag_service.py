from docmind.domain.models import RAGResponse
from docmind.services.generation.base import Generator
from docmind.services.generation.prompt_builder import PromptBuilder
from docmind.services.search_service import SearchService


class RAGService:
    """Orchestrates retrieval, prompt construction, and generation."""

    NO_RESULTS_MESSAGE = "I couldn't find any relevant information in the uploaded documents."

    def __init__(
        self,
        search_service: SearchService,
        generator: Generator,
    ) -> None:
        self.search_service = search_service
        self.generator = generator

    def ask(self, question: str, top_k: int = 5) -> RAGResponse:
        """Answer a question using retrieved document context."""

        results = self.search_service.search(
            query=question,
            top_k=top_k,
        )

        # Avoid an unnecessary paid LLM call when nothing relevant was found.
        if not results:
            return RAGResponse(
                answer=self.NO_RESULTS_MESSAGE,
                sources=[],
            )

        user_prompt = PromptBuilder.build_user_prompt(
            question=question,
            results=results,
        )

        answer = self.generator.generate(
            prompt=user_prompt,
            system=PromptBuilder.SYSTEM_PROMPT,
        )

        return RAGResponse(
            answer=answer,
            sources=results,
        )
    