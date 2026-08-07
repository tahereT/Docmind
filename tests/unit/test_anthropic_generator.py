from unittest.mock import MagicMock, patch

import pytest

from docmind.core.config import settings
from docmind.services.generation.anthropic_generator import AnthropicGenerator


def test_generate_calls_anthropic_and_returns_text() -> None:
    """Mocks the Anthropic client - runs every time, costs nothing, needs no key."""

    with patch(
        "docmind.services.generation.anthropic_generator.Anthropic"
    ) as MockAnthropic:
        mock_client = MockAnthropic.return_value
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="hello")]
        mock_client.messages.create.return_value = mock_response

        generator = AnthropicGenerator(
            api_key="fake-key",
            model="claude-haiku-4-5",
        )

        result = generator.generate("Say hello")

        assert result == "hello"
        mock_client.messages.create.assert_called_once_with(
            model="claude-haiku-4-5",
            max_tokens=1024,
            system=None,
            messages=[{"role": "user", "content": "Say hello"}],
        )


@pytest.mark.skipif(
    not settings.anthropic_api_key,
    reason="Requires a real ANTHROPIC_API_KEY - run manually, not in the default suite.",
)
def test_generate_returns_text_from_real_api() -> None:
    """Smoke test against the real API. Costs a tiny amount - run manually only."""

    generator = AnthropicGenerator(
        api_key=settings.anthropic_api_key,
        model=settings.generation_model,
    )

    response = generator.generate("Respond with exactly the word 'hello'.")

    assert isinstance(response, str)
    assert response.strip() != ""
