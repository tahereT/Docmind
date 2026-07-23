from pathlib import Path

import fitz

from docmind.domain.models import Document, Page
from docmind.services.extraction.base import Extractor
from docmind.core.exceptions import InvalidDocumentError


class PyMuPDFExtractor(Extractor):
    """Extract text from PDF files using PyMuPDF."""

    def extract(
        self,
        file_path: Path,
        document_id: str,
        file_name: str,
    ) -> Document:
        
        try:
            with fitz.open(file_path) as pdf:
                pages = [
                    Page(
                        number=page.number + 1,
                        text=page.get_text(),
                    )
                    for page in pdf
                ]
        except fitz.FileNotFoundError as exc:
            raise FileNotFoundError(file_path) from exc

        except fitz.FileDataError as exc:
            raise InvalidDocumentError(
                f"Invalid PDF file: {file_name}"
            ) from exc

        return Document(
            id=document_id,
            filename=file_name,
            pages=pages,
        )