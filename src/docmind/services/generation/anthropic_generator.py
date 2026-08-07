from anthropic import Anthropic

from docmind.services.generation.base import Generator


class AnthropicGenerator(Generator):
    """Generator implementation using Anthropic."""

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

        return response.content[0].text