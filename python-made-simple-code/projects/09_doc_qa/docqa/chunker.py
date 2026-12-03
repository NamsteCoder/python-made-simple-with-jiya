"""Cut pages into overlapping chunks small enough to send to a model."""

import re
from dataclasses import dataclass

CHUNK_SIZE = 500


@dataclass(frozen=True)
class Chunk:
    source: str
    page: int
    text: str


def split_text(text: str, size: int = CHUNK_SIZE) -> list[str]:
    """Split text into pieces of about `size` characters, on sentence ends.

    Each piece after the first begins with the last sentence of the piece
    before it, so an idea that crosses a boundary is never cut in half.
    """
    sentences = re.split(r"(?<=[.!?])\s+", " ".join(text.split()))
    pieces: list[str] = []
    current: list[str] = []
    for sentence in sentences:
        if current and len(" ".join(current + [sentence])) > size:
            pieces.append(" ".join(current))
            current = [current[-1]]
        current.append(sentence)
    if current:
        pieces.append(" ".join(current))
    return pieces


def chunk_pages(source: str, pages: list[tuple[int, str]]) -> list[Chunk]:
    """Turn the pages of one document into chunks that remember their origin."""
    return [
        Chunk(source, number, piece)
        for number, text in pages
        for piece in split_text(text)
    ]
