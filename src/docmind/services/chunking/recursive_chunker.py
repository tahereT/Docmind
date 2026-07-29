from __future__ import annotations
from uuid import uuid4

from docmind.domain.models import Chunk, Document
from docmind.services.chunking.base import Chunker


class RecursiveCharacterChunker(Chunker):
    """Split documents recursively on increasingly fine separators."""

    SEPARATORS = (
        "\n\n",  # paragraphs
        "\n",    # lines
        ". ",    # sentences
        " ",     # words
        "",      # characters (fallback)
    )

    def __init__(self, chunk_size: int, chunk_overlap: int) -> None:
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")

        if chunk_overlap < 0:
            raise ValueError("chunk_overlap cannot be negative")

        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size")

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk(self, document: Document) -> list[Chunk]:
        """Split a document into chunks while preserving page numbers."""
        chunks: list[Chunk] = []
        chunk_index = 0

        for page in document.pages:
            texts = self._split_text(page.text)

            for text in texts:
                if not text.strip():
                    continue

                chunks.append(
                    Chunk(
                        id=str(uuid4()),
                        document_id=document.id,
                        file_name=document.filename,
                        text=text,
                        index=chunk_index,
                        page=page.number,
                    )
                )
                chunk_index += 1

        return chunks

    def _split_text(
        self,
        text: str,
        separator_index: int = 0,
    ) -> list[str]:
        """
        Recursively split text into chunks no larger than chunk_size.

        Strategy:
        1. Split using the current separator.
        2. Small pieces are buffered.
        3. Oversized pieces recurse using the next separator.
        4. Buffer is merged only once at this level.
        """

        if len(text) <= self.chunk_size:
            return [text]

        separator = self.SEPARATORS[separator_index]

        # Final fallback: hard character split
        if separator == "":
            return [
                text[i:i + self.chunk_size]
                for i in range(0, len(text), self.chunk_size)
            ]

        raw_pieces = text.split(separator)

        result: list[str] = []
        buffer: list[str] = []

        for piece in raw_pieces:

            # Skip empty pieces produced by consecutive separators
            if not piece:
                continue

            if len(piece) <= self.chunk_size:
                buffer.append(piece)
                continue

            # Flush buffered siblings before recursion.
            if buffer:
                result.extend(
                    self._merge_splits(buffer, separator)
                )
                buffer.clear()

            # Recurse on oversized piece.
            result.extend(
                self._split_text(
                    piece,
                    separator_index + 1,
                )
            )

        # Flush remaining buffered pieces.
        if buffer:
            result.extend(
                self._merge_splits(buffer, separator)
            )

        return result

    def _try_append(
        self,
        current_pieces: list[str],
        current_length: int,
        piece: str,
        separator: str,
    ) -> tuple[list[str], int, bool]:
        """Append piece if it fits within chunk_size; otherwise leave unchanged."""
        separator_length = len(separator) if current_pieces else 0
        piece_length = len(piece)

        if current_length + separator_length + piece_length > self.chunk_size:
            return current_pieces, current_length, False

        current_pieces.append(piece)
        current_length += separator_length + piece_length
        return current_pieces, current_length, True

    def _build_overlap(
        self,
        current_pieces: list[str],
        separator: str,
    ) -> tuple[list[str], int]:
        """Take pieces off the tail of current_pieces up to chunk_overlap."""
        overlap_pieces: list[str] = []
        overlap_length = 0

        for previous_piece in reversed(current_pieces):
            additional = len(previous_piece)

            if overlap_pieces:
                additional += len(separator)

            if overlap_length + additional > self.chunk_overlap:
                break

            overlap_pieces.insert(0, previous_piece)
            overlap_length += additional

        return overlap_pieces, overlap_length

    def _merge_splits(
        self,
        pieces: list[str],
        separator: str,
    ) -> list[str]:
        """
        Greedily merge small pieces into chunks while preserving overlap.
        """

        if not pieces:
            return []

        chunks: list[str] = []

        current_pieces: list[str] = []
        current_length = 0

        for piece in pieces:
            current_pieces, current_length, fit = self._try_append(
                current_pieces, current_length, piece, separator
            )

            if fit:
                continue

            # Emit current chunk, then seed the next one with overlap.
            chunks.append(separator.join(current_pieces))
            current_pieces, current_length = self._build_overlap(
                current_pieces, separator
            )

            # The mandatory piece goes through the exact same fit check as
            # every other piece -- no unconditional append after reseeding.
            current_pieces, current_length, fit = self._try_append(
                current_pieces, current_length, piece, separator
            )

            if not fit:
                # Overlap alone leaves no room for the piece: emit the
                # overlap as its own small chunk and start fresh with piece.
                if current_pieces:
                    chunks.append(separator.join(current_pieces))
                current_pieces = [piece]
                current_length = len(piece)

        if current_pieces:
            chunks.append(separator.join(current_pieces))

        return chunks