"""Build, save, load and search the index of chunks."""

import json
import math
import re
from dataclasses import asdict
from pathlib import Path

from .chunker import Chunk, chunk_pages
from .loader import find_documents, read_pages

INDEX_FILE = Path("docqa_index.json")
MIN_MATCHES = 2
TOP_CHUNKS = 3

STOP_WORDS = {
    "a", "an", "and", "are", "at", "be", "by", "can", "do", "does", "for", "from",
    "get", "how", "i", "if", "in", "is", "it", "many", "me", "much", "must", "my",
    "not", "of", "on", "or", "should", "that", "the", "this", "to", "we", "what",
    "when", "who", "will", "with", "you", "your",
}


class IndexMissingError(Exception):
    """Raised when a question is asked before an index exists."""


def build_index(folder: Path) -> list[Chunk]:
    """Read every document in the folder and return all their chunks."""
    chunks: list[Chunk] = []
    for path in find_documents(folder):
        chunks.extend(chunk_pages(path.name, read_pages(path)))
    return chunks


def save_index(chunks: list[Chunk], path: Path = INDEX_FILE) -> None:
    data = [asdict(chunk) for chunk in chunks]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def load_index(path: Path = INDEX_FILE) -> list[Chunk]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise IndexMissingError("No index yet. Run: python main.py index docs") from None
    return [Chunk(**item) for item in data]


def words(text: str) -> set[str]:
    """Return the meaningful words of a text, lower-case, plurals trimmed."""
    found = set()
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        if word in STOP_WORDS:
            continue
        if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        found.add(word)
    return found


def search(question: str, chunks: list[Chunk], top: int = TOP_CHUNKS) -> list[tuple[float, Chunk]]:
    """Return the best-matching chunks as (score, chunk), best first.

    A shared word scores more when it is rare across the documents.
    """
    question_words = words(question)
    chunk_words = [words(chunk.text) for chunk in chunks]
    scored = []
    for chunk, its_words in zip(chunks, chunk_words):
        shared = question_words & its_words
        if len(shared) < MIN_MATCHES:
            continue
        score = 0.0
        for word in shared:
            containing = sum(1 for other in chunk_words if word in other)
            score += math.log(1 + len(chunks) / containing)
        scored.append((round(score, 2), chunk))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[:top]
