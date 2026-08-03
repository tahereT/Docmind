from abc import ABC, abstractmethod
from pathlib import Path

from docmind.domain.models import Document


class Extractor(ABC):
    """Interface for document extractors."""

    @abstractmethod
    def extract(
        self,
        file_path: Path,
        document_id: str,
        filename: str,
    ) -> Document:
        """Extract a Document from a file."""
        pass