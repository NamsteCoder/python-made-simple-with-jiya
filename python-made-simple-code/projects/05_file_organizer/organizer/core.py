"""Plan, apply and undo the sorting of a folder's files into sub-folders."""

import csv
import logging
import shutil
from pathlib import Path

logger = logging.getLogger(__name__)

UNDO_FILE = ".organizer_undo.csv"
CATEGORIES = {
    "images": [".jpg", ".jpeg", ".png", ".gif"],
    "documents": [".pdf", ".docx", ".txt", ".pptx"],
    "data": [".csv", ".xlsx", ".json"],
    "music": [".mp3", ".wav"],
    "videos": [".mp4", ".mov"],
    "archives": [".zip", ".rar"],
}
OTHER = "other"


class OrganizerError(Exception):
    """Raised when the organizer cannot do what was asked."""


def category_for(path: Path) -> str:
    """Return the name of the sub-folder a file belongs in."""
    suffix = path.suffix.lower()
    for category, suffixes in CATEGORIES.items():
        if suffix in suffixes:
            return category
    return OTHER


def free_name(destination: Path, taken: set[Path]) -> Path:
    """Return destination, or a numbered variant if that name is in use."""
    candidate = destination
    counter = 1
    while candidate.exists() or candidate in taken:
        candidate = destination.with_stem(f"{destination.stem}_{counter}")
        counter += 1
    return candidate


def plan_moves(folder: Path) -> list[tuple[Path, Path]]:
    """Return (source, destination) pairs for every file in the folder.

    Nothing is moved. Sub-folders and hidden files are left alone.
    """
    if not folder.is_dir():
        raise OrganizerError(f"Not a folder: {folder}")
    moves: list[tuple[Path, Path]] = []
    taken: set[Path] = set()
    for source in sorted(folder.iterdir()):
        if not source.is_file() or source.name.startswith("."):
            continue
        destination = free_name(folder / category_for(source) / source.name, taken)
        taken.add(destination)
        moves.append((source, destination))
    return moves


def apply_moves(folder: Path, moves: list[tuple[Path, Path]]) -> int:
    """Move the files and record each move so that it can be undone."""
    undo_path = folder / UNDO_FILE
    done = 0
    with open(undo_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["source", "destination"])
        for source, destination in moves:
            destination.parent.mkdir(exist_ok=True)
            shutil.move(source, destination)
            writer.writerow([source.name, str(destination.relative_to(folder))])
            logger.info("Moved %s -> %s", source.name, destination.relative_to(folder))
            done += 1
    return done


def undo(folder: Path) -> int:
    """Put back the files moved by the last run. Return how many were restored."""
    undo_path = folder / UNDO_FILE
    if not undo_path.exists():
        raise OrganizerError("Nothing to undo in this folder")
    with open(undo_path, newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    restored = 0
    for row in reversed(rows):
        current = folder / row["destination"]
        original = folder / row["source"]
        if not current.exists():
            logger.warning("Cannot restore %s: it is no longer there", row["destination"])
            continue
        if original.exists():
            logger.warning("Cannot restore %s: a file with that name exists", row["source"])
            continue
        shutil.move(current, original)
        logger.info("Restored %s", row["source"])
        restored += 1
        if not any(current.parent.iterdir()):
            current.parent.rmdir()
    undo_path.unlink()
    return restored
