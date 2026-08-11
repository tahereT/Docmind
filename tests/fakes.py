from docmind.services.generation.base import Generator


class FakeGenerator(Generator):
    """A Generator stand-in for tests: no network call, no cost, instant."""

    def __init__(self, response: str = "This is a fake answer for testing.") -> None:
        self.response = response
        self.last_prompt: str | None = None
        self.last_system: str | None = None

    def generate(
        self,
        prompt: str,
        system: str | None = None,
    ) -> str:
        self.last_prompt = prompt
        self.last_system = system
        return self.response
