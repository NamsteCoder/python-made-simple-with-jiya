"""Data access for tasks. All SQL lives in this module."""

import sqlite3
from contextlib import closing

DB_FILE = "todo.db"
SORT_COLUMNS = {
    "created": "id",
    "due": "due_date IS NULL, due_date",
    "priority": "priority DESC, id",
}
UPDATABLE = ("title", "notes", "priority", "due_date", "done")


def get_connection():
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables():
    with closing(get_connection()) as connection, connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                notes TEXT NOT NULL DEFAULT '',
                priority INTEGER NOT NULL DEFAULT 2 CHECK (priority BETWEEN 1 AND 3),
                due_date TEXT,
                done INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1)),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def _filters(done, priority, search):
    """Build the WHERE clause and its values from the optional filters."""
    conditions, values = [], []
    if done is not None:
        conditions.append("done = ?")
        values.append(int(done))
    if priority is not None:
        conditions.append("priority = ?")
        values.append(priority)
    if search:
        conditions.append("(title LIKE ? OR notes LIKE ?)")
        values.extend([f"%{search}%", f"%{search}%"])
    where = "WHERE " + " AND ".join(conditions) if conditions else ""
    return where, values


def list_tasks(done=None, priority=None, search=None, sort="created", limit=20, offset=0):
    """Return (tasks on this page, total number that match the filters)."""
    where, values = _filters(done, priority, search)
    order = SORT_COLUMNS[sort]
    with closing(get_connection()) as connection:
        total = connection.execute(f"SELECT COUNT(*) FROM tasks {where}", values).fetchone()[0]
        rows = connection.execute(
            f"SELECT * FROM tasks {where} ORDER BY {order} LIMIT ? OFFSET ?",
            values + [limit, offset],
        ).fetchall()
    return [dict(row) for row in rows], total


def get_task(task_id):
    with closing(get_connection()) as connection:
        row = connection.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return dict(row) if row else None


def create_task(title, notes="", priority=2, due_date=None):
    """Insert a task and return its new id."""
    with closing(get_connection()) as connection, connection:
        cursor = connection.execute(
            "INSERT INTO tasks (title, notes, priority, due_date) VALUES (?, ?, ?, ?)",
            (title, notes, priority, due_date),
        )
        return cursor.lastrowid


def update_task(task_id, changes):
    """Apply a dictionary of changes. Return True if the task exists."""
    columns = [column for column in changes if column in UPDATABLE]
    with closing(get_connection()) as connection, connection:
        if columns:
            assignments = ", ".join(f"{column} = ?" for column in columns)
            values = [changes[column] for column in columns]
            connection.execute(
                f"UPDATE tasks SET {assignments} WHERE id = ?", values + [task_id]
            )
        row = connection.execute("SELECT id FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return row is not None


def delete_task(task_id):
    with closing(get_connection()) as connection, connection:
        cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        return cursor.rowcount == 1


def statistics(today):
    """Return counts for the summary endpoint. `today` is 'YYYY-MM-DD'."""
    with closing(get_connection()) as connection:
        row = connection.execute(
            """
            SELECT COUNT(*) AS total,
                   COALESCE(SUM(done), 0) AS done,
                   COALESCE(SUM(done = 0 AND due_date < ?), 0) AS overdue
            FROM tasks
            """,
            (today,),
        ).fetchone()
    return {
        "total": row["total"],
        "done": row["done"],
        "pending": row["total"] - row["done"],
        "overdue": row["overdue"],
    }
