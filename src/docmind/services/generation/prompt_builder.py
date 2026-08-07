from docmind.domain.search import SearchResult


class PromptBuilder:

    SYSTEM_PROMPT = """
You are a helpful AI assistant.

Answer the user's question using ONLY the provided document excerpts.

Rules:
- Do not use outside knowledge.
- If the answer is not contained in the excerpts,
  say you do not know.
- Never invent facts.
- Cite every factual statement using the source numbers,
  for example [1].
""".strip()

    @classmethod
    def build_user_prompt(
        cls,
        question: str,
        results: list[SearchResult],
    ) -> str:

        lines = ["Sources", ""]

        for i, result in enumerate(results, start=1):
            lines.extend(
                [
                    f"[{i}]",
                    f"Document: {result.filename}",
                    f"Page: {result.page}",
                    "",
                    result.text,
                    "",
                    "-" * 40,
                    "",
                ]
            )

        lines.extend(
            [
                "Question",
                "",
                question,
                "",
                "Answer:",
            ]
        )

        return "\n".join(lines)