from abc import ABC, abstractmethod

class Generator(ABC):
    """Generate text from a prompt."""

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system: str | None = None,
    ) -> str:
        """Generate a response from the given prompt."""