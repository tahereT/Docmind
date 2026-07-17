from pathlib import Path

import fitz

from docmind.domain.models import Document, Page
from docmind.services.extraction.base import Extractor


class PyMuPDFExtractor(Extractor):
    """Extract text from PDF files using PyMuPDF."""

    def extract(self, file_path: Path) -> Document:
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        with fitz.open(file_path) as pdf:
            pages = [
                Page(
                    number=page.number + 1,  # PyMuPDF starts at 0
                    text=page.get_text(),
                )
                for page in pdf
            ]

        return Document(
            id=file_path.stem,
            filename=file_path.name,
            pages=pages,
        )