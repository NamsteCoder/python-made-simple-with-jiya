"""Read documents from disk as pages of plain text."""

import logging
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PyPdfError

SUPPORTED = {".pdf", ".txt", ".md"}

logger = logging.getLogger(__name__)


class DocumentError(Exception):
    """Raised when a document cannot be read."""


def find_documents(folder: Path) -> list[Path]:
    """Return the supported files in a folder, in name order."""
    if not folder.is_dir():
        raise DocumentError(f"{folder} is not a folder")
    return sorted(
        path for path in folder.iterdir()
        if path.is_file() and path.suffix.lower() in SUPPORTED
    )


def read_pages(path: Path) -> list[tuple[int, str]]:
    """Return (page number, text) pairs. Pages are numbered from 1.

    A text file counts as one page. Pages with no text are left out.
    """
    try:
        if path.suffix.lower() == ".pdf":
            reader = PdfReader(path)
            texts = [page.extract_text() or "" for page in reader.pages]
        else:
            texts = [path.read_text(encoding="utf-8")]
    except (OSError, UnicodeDecodeError, PyPdfError) as error:
        raise DocumentError(f"Cannot read {path.name}: {error}") from None

    pages = [(number, text) for number, text in enumerate(texts, start=1) if text.strip()]
    if not pages:
        logger.warning("%s has no readable text. Is it a scanned document?", path.name)
    return pages
