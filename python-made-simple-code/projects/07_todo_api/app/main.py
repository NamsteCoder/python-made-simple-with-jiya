"""The To-Do REST API. Start it with:  fastapi dev app/main.py"""

from datetime import date

from fastapi import FastAPI, HTTPException, Query

from . import database
from .schemas import SortOrder, Statistics, Task, TaskCreate, TaskPage, TaskUpdate

app = FastAPI(title="To-Do API", version="1.0.0")
database.create_tables()


def task_or_404(task_id: int) -> dict:
    task = database.get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return task


@app.get("/tasks/stats")
def read_statistics() -> Statistics:
    return database.statistics(date.today().isoformat())


@app.get("/tasks")
def read_tasks(
    done: bool | None = None,
    priority: int | None = Query(default=None, ge=1, le=3),
    search: str | None = Query(default=None, max_length=50),
    sort: SortOrder = "created",
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> TaskPage:
    items, total = database.list_tasks(done, priority, search, sort, limit, offset)
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@app.get("/tasks/{task_id}")
def read_task(task_id: int) -> Task:
    return task_or_404(task_id)


@app.post("/tasks", status_code=201)
def create_task(new_task: TaskCreate) -> Task:
    due = new_task.due_date.isoformat() if new_task.due_date else None
    task_id = database.create_task(new_task.title, new_task.notes, new_task.priority, due)
    return database.get_task(task_id)


@app.patch("/tasks/{task_id}")
def update_task(task_id: int, changes: TaskUpdate) -> Task:
    values = changes.model_dump(exclude_unset=True)
    if values.get("due_date") is not None:
        values["due_date"] = values["due_date"].isoformat()
    for field in ("title", "notes", "priority", "done"):
        if field in values and values[field] is None:
            raise HTTPException(status_code=422, detail=f"{field} cannot be null")
    if not database.update_task(task_id, values):
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return database.get_task(task_id)


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int) -> None:
    if not database.delete_task(task_id):
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
