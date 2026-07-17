import pytest

from docmind.domain.models import Document, Page
from docmind.services.chunking.recursive_chunker import (
    RecursiveCharacterChunker,
)


def make_document(text: str) -> Document:
    return Document(
        id="doc-1",
        filename="../fixtures/test.pdf",
        pages=[
            Page(
                number=1,
                text=text,
            )
        ],
    )

def test_short_text_returns_single_chunk():
    chunker = RecursiveCharacterChunker(
        chunk_size=100,
        chunk_overlap=20,
    )

    document = make_document("Hello world!")

    chunks = chunker.chunk(document)

    assert len(chunks) == 1
    assert chunks[0].text == "Hello world!"
    assert chunks[0].page == 1

@pytest.mark.parametrize(
    ("chunk_size", "chunk_overlap"),
    [
        (0, 0),
        (-1, 0),
        (10, -1),
        (10, 10),
        (10, 11),
    ],
)
def test_invalid_constructor_arguments(
    chunk_size: int,
    chunk_overlap: int,
):
    with pytest.raises(ValueError):
        RecursiveCharacterChunker(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

@pytest.mark.parametrize(
    ("chunk_size", "chunk_overlap"),
    [
        (10, 0),
        (10, 2),
        (10, 5),
        (20, 5),
        (50, 10),
    ],
)
def test_chunks_never_exceed_chunk_size(
    chunk_size: int,
    chunk_overlap: int,
):
    chunker = RecursiveCharacterChunker(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )

    text = (
        "aaaaa bbbbb ccccc ddddd "
        "eeeee fffff ggggg hhhhh "
        "iiiii jjjjj"
    )

    chunks = chunker.chunk(make_document(text))

    assert chunks

    assert all(
        len(chunk.text) <= chunk_size
        for chunk in chunks
    )

def test_no_unexpected_separators_are_inserted():
    chunker = RecursiveCharacterChunker(
        chunk_size=10,
        chunk_overlap=5,
    )

    text = "aaaaa bbbbb ccccc ddddd"

    chunks = chunker.chunk(make_document(text))

    for chunk in chunks:
        assert "\n" not in chunk.text
        assert "\r" not in chunk.text
        assert ". " not in chunk.text

def test_empty_page_returns_no_chunks():
    chunker = RecursiveCharacterChunker(
        chunk_size=100,
        chunk_overlap=10,
    )

    chunks = chunker.chunk(make_document(""))

    assert chunks == []

def test_zero_overlap_creates_no_duplicate_boundaries():
    chunker = RecursiveCharacterChunker(
        chunk_size=10,
        chunk_overlap=0,
    )

    text = "aaaaa bbbbb ccccc ddddd"

    chunks = chunker.chunk(make_document(text))

    for first, second in zip(chunks, chunks[1:]):
        assert not second.text.startswith(
            first.text[-1:]
        )

def test_overlap_is_preserved():
    overlap = 5

    chunker = RecursiveCharacterChunker(
        chunk_size=12,
        chunk_overlap=overlap,
    )

    text = "aaaaa bbbbb ccccc ddddd"

    chunks = chunker.chunk(make_document(text))

    assert len(chunks) > 1

    for first, second in zip(chunks, chunks[1:]):
        suffix = first.text[-overlap:]

        assert suffix in second.text
    
def test_word_only_input_does_not_invent_separators():
    chunker = RecursiveCharacterChunker(
        chunk_size=10,
        chunk_overlap=5,
    )

    text = "aaaaa bbbbb ccccc ddddd"

    chunks = chunker.chunk(make_document(text))

    for chunk in chunks:
        assert "\n\n" not in chunk.text
        assert "\n" not in chunk.text
        assert ". " not in chunk.text