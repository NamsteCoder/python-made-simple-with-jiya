from pathlib import Path

import pytest

from organizer.core import (
    UNDO_FILE,
    OrganizerError,
    apply_moves,
    category_for,
    plan_moves,
    undo,
)

FILES = ["holiday.jpg", "Report FINAL.PDF", "marks.csv", "song.mp3", "notes", "setup.exe"]


@pytest.fixture
def folder(tmp_path):
    """A temporary folder holding six files and one sub-folder."""
    for name in FILES:
        (tmp_path / name).write_text(name, encoding="utf-8")
    (tmp_path / "old").mkdir()
    (tmp_path / "old" / "budget.csv").write_text("x", encoding="utf-8")
    return tmp_path


def names(folder):
    """Every file under the folder, as sorted relative paths."""
    found = [path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file()]
    return sorted(found)


@pytest.mark.parametrize(
    "filename, expected",
    [
        ("photo.jpg", "images"),
        ("PHOTO.JPG", "images"),
        ("Report FINAL.PDF", "documents"),
        ("archive.tar.zip", "archives"),
        ("notes", "other"),
        ("setup.exe", "other"),
    ],
)
def test_category_for(filename, expected):
    assert category_for(Path(filename)) == expected


def test_plan_lists_every_file_and_moves_nothing(folder):
    before = names(folder)
    moves = plan_moves(folder)
    assert len(moves) == len(FILES)
    assert names(folder) == before


def test_apply_sorts_files_and_leaves_subfolders_alone(folder):
    apply_moves(folder, plan_moves(folder))
    assert names(folder) == [
        UNDO_FILE,
        "data/marks.csv",
        "documents/Report FINAL.PDF",
        "images/holiday.jpg",
        "music/song.mp3",
        "old/budget.csv",
        "other/notes",
        "other/setup.exe",
    ]


def test_second_run_has_nothing_to_do(folder):
    apply_moves(folder, plan_moves(folder))
    assert plan_moves(folder) == []


def test_existing_file_is_never_overwritten(folder):
    (folder / "data").mkdir()
    (folder / "data" / "marks.csv").write_text("OLD", encoding="utf-8")
    apply_moves(folder, plan_moves(folder))
    assert (folder / "data" / "marks.csv").read_text(encoding="utf-8") == "OLD"
    assert (folder / "data" / "marks_1.csv").read_text(encoding="utf-8") == "marks.csv"


def test_undo_restores_the_folder_exactly(folder):
    before = names(folder)
    apply_moves(folder, plan_moves(folder))
    assert undo(folder) == len(FILES)
    assert names(folder) == before
    assert not (folder / "images").exists()


def test_undo_without_a_previous_run_is_an_error(folder):
    with pytest.raises(OrganizerError):
        undo(folder)


def test_plan_rejects_a_path_that_is_not_a_folder(folder):
    with pytest.raises(OrganizerError):
        plan_moves(folder / "holiday.jpg")
