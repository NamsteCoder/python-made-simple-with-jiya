from datetime import date

import pytest
from pydantic import ValidationError

from app.schemas import Task, TaskCreate, TaskUpdate


def test_create_applies_defaults_and_tidies_the_title():
    task = TaskCreate(title="  Buy   milk  ")
    assert (task.title, task.notes, task.priority, task.due_date) == ("Buy milk", "", 2, None)


def test_due_date_is_parsed_from_text():
    assert TaskCreate(title="x", due_date="2026-12-10").due_date == date(2026, 12, 10)


@pytest.mark.parametrize(
    "data",
    [
        {},
        {"title": "   "},
        {"title": "x" * 101},
        {"title": "x", "priority": 0},
        {"title": "x", "priority": 4},
        {"title": "x", "due_date": "next week"},
        {"title": "x", "done": True},
        {"title": "x", "id": 7},
    ],
)
def test_create_rejects_bad_input(data):
    with pytest.raises(ValidationError):
        TaskCreate(**data)


def test_update_knows_which_fields_were_sent():
    changes = TaskUpdate(done=True)
    assert changes.model_dump(exclude_unset=True) == {"done": True}
    assert TaskUpdate().model_dump(exclude_unset=True) == {}
    assert TaskUpdate(due_date=None).model_dump(exclude_unset=True) == {"due_date": None}


def test_output_model_converts_database_values():
    row = {"id": 1, "title": "Buy milk", "notes": "", "priority": 2,
           "due_date": "2026-12-10", "done": 1, "created_at": "2026-12-03 01:30:00"}
    task = Task.model_validate(row)
    assert task.done is True and task.due_date == date(2026, 12, 10)
