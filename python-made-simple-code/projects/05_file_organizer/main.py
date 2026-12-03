"""File Organizer: sort the files of a folder into sub-folders by type.

    python main.py FOLDER            preview only
    python main.py FOLDER --apply    really move the files
    python main.py FOLDER --undo     put back the files of the last run
"""

import argparse
import logging
import sys
from pathlib import Path

from organizer.core import OrganizerError, apply_moves, plan_moves, undo

LOG_FILE = Path(__file__).resolve().parent / "organizer.log"


def parse_args(arguments: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Sort files into folders by type.")
    parser.add_argument("folder", type=Path, help="the folder to organise")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--apply", action="store_true", help="really move the files")
    group.add_argument("--undo", action="store_true", help="undo the last run")
    return parser.parse_args(arguments)


def run(args: argparse.Namespace) -> int:
    if args.undo:
        count = undo(args.folder)
        print(f"Restored {count} files.")
        return 0

    moves = plan_moves(args.folder)
    if not moves:
        print("Nothing to organise.")
        return 0
    for source, destination in moves:
        print(f"{source.name}  ->  {destination.relative_to(args.folder)}")

    if args.apply:
        count = apply_moves(args.folder, moves)
        print(f"Moved {count} files. Run again with --undo to put them back.")
    else:
        print(f"Preview only: {len(moves)} files would move. Add --apply to do it.")
    return 0


def main() -> int:
    logging.basicConfig(
        filename=LOG_FILE,
        level=logging.INFO,
        format="%(asctime)s %(levelname)-8s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        encoding="utf-8",
    )
    args = parse_args()
    try:
        return run(args)
    except OrganizerError as error:
        print(f"Error: {error}")
        return 1
    except OSError as error:
        logging.getLogger(__name__).exception("Unexpected file error")
        print(f"A file operation failed: {error}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
