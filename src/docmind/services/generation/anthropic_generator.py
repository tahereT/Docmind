from anthropic import Anthropic
from anthropic import AuthenticationError, RateLimitError

from docmind.core.exceptions import (
    LLMAuthenticationError,
    LLMRateLimitError,
)
from docmind.services.generation.base import Generator


class AnthropicGenerator(Generator):
    def __init__(
        self,
        api_key: str,
        model: str,
    ) -> None:
        self.client = Anthropic(api_key=api_key)
        self.model = model

    def generate(
        self,
        prompt: str,
        system: str | None = None,
    ) -> str:
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                system=system,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
            )

        except AuthenticationError as exc:
            raise LLMAuthenticationError(
                "LLM provider authentication failed"
            ) from exc

        except RateLimitError as exc:
            raise LLMRateLimitError(
                "LLM provider rate limit exceeded"
            ) from exc

        return response.content[0].text