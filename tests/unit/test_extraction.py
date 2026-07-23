from pathlib import Path

import pytest

from docmind.services.extraction.pdf_extractor import PyMuPDFExtractor


FIXTURE_DIR = Path(__file__).parent.parent / "fixtures"
SAMPLE_PDF = FIXTURE_DIR / "sample.pdf"
TEST_DOCUMENT_ID = "doc-123"
FILE_NAME = "sample.pdf"


@pytest.fixture
def extractor() -> PyMuPDFExtractor:
    """Return a PDF extractor instance."""
    return PyMuPDFExtractor()


def test_extract_returns_document(extractor: PyMuPDFExtractor) -> None:
    """Extractor returns a Document with expected metadata."""

    document = extractor.extract(
        SAMPLE_PDF,
        TEST_DOCUMENT_ID,
        FILE_NAME,
    )

    assert document.id == TEST_DOCUMENT_ID
    assert document.filename == "sample.pdf"


def test_extract_page_count(extractor: PyMuPDFExtractor) -> None:
    """All PDF pages are extracted."""

    document = extractor.extract(
        SAMPLE_PDF,
        TEST_DOCUMENT_ID,
        FILE_NAME,
    )

    assert len(document.pages) == 3


def test_page_numbers_are_one_indexed(
    extractor: PyMuPDFExtractor,
) -> None:
    """Page numbering should start at 1."""

    document = extractor.extract(
        SAMPLE_PDF,
        TEST_DOCUMENT_ID,
        FILE_NAME,
    )

    page_numbers = [page.number for page in document.pages]

    assert page_numbers == [1, 2, 3]


def test_extract_contains_expected_text(
    extractor: PyMuPDFExtractor,
) -> None:
    """Known text should be extracted from each page."""

    document = extractor.extract(
        SAMPLE_PDF,
        TEST_DOCUMENT_ID,
        FILE_NAME,
    )

    assert "Hello from page 1" in document.pages[0].text
    assert "Hello from page 2" in document.pages[1].text
    assert "Hello from page 3" in document.pages[2].text


def test_pages_are_not_empty(
    extractor: PyMuPDFExtractor,
) -> None:
    """Every extracted page should contain text."""

    document = extractor.extract(
        SAMPLE_PDF,
        TEST_DOCUMENT_ID,
        FILE_NAME,
    )

    assert all(page.text.strip() for page in document.pages)


def test_nonexistent_file_raises_file_not_found(
    extractor: PyMuPDFExtractor,
) -> None:
    with pytest.raises(FileNotFoundError):
        extractor.extract(
            Path("does_not_exist.pdf"),
            TEST_DOCUMENT_ID,
            FILE_NAME,
        )