"""The shapes of the data that travel in and out of the API."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _clean_title(value: str) -> str:
    value = " ".join(value.split())
    if not value:
        raise ValueError("the title must not be blank")
    return value


class TaskCreate(BaseModel):
    """What a client sends to create a task."""

    model_config = ConfigDict(extra="forbid")

    title: str = Field(max_length=100)
    notes: str = Field(default="", max_length=500)
    priority: int = Field(default=2, ge=1, le=3)
    due_date: date | None = None

    @field_validator("title")
    @classmethod
    def title_is_not_blank(cls, value: str) -> str:
        return _clean_title(value)


class TaskUpdate(BaseModel):
    """What a client sends to change a task. Every field is optional."""

    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, max_length=100)
    notes: str | None = Field(default=None, max_length=500)
    priority: int | None = Field(default=None, ge=1, le=3)
    due_date: date | None = None
    done: bool | None = None

    @field_validator("title")
    @classmethod
    def title_is_not_blank(cls, value: str | None) -> str | None:
        return None if value is None else _clean_title(value)


class Task(BaseModel):
    """What the API sends back for one task."""

    id: int
    title: str
    notes: str
    priority: int
    due_date: date | None
    done: bool
    created_at: str


class TaskPage(BaseModel):
    """One page of a list of tasks."""

    items: list[Task]
    total: int
    limit: int
    offset: int


class Statistics(BaseModel):
    total: int
    done: int
    pending: int
    overdue: int


SortOrder = Literal["created", "due", "priority"]
