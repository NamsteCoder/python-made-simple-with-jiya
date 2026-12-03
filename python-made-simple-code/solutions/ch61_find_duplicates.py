"""Report files with the same name and size. Deletes nothing."""

import sys
from pathlib import Path


def find_duplicates(folder):
    groups = {}
    for path in folder.rglob("*"):
        if path.is_file():
            key = (path.name, path.stat().st_size)
            groups.setdefault(key, []).append(path)
    return {key: paths for key, paths in groups.items() if len(paths) > 1}


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        print("Usage: python find_duplicates.py FOLDER")
        return 1
    folder = Path(sys.argv[1])
    duplicates = find_duplicates(folder)
    for (name, size), paths in sorted(duplicates.items()):
        print(f"{name} ({size} bytes)")
        for path in sorted(paths):
            print("   ", path.relative_to(folder))
    print(f"{len(duplicates)} group(s) of likely duplicates")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
