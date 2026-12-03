"""Data access. All SQL lives in this module."""

import sqlite3
from contextlib import closing

from . import settings

EMPLOYEE_COLUMNS = ("name", "email", "job_title", "department_id")
EMPLOYEE_SELECT = """
    SELECT e.id, e.name, e.email, e.job_title, e.salary, e.joined_on, e.is_active,
           e.department_id, d.name AS department
    FROM employees AS e
    JOIN departments AS d ON d.id = e.department_id
"""


class DuplicateError(Exception):
    """A unique value (username, email, department name) is already taken."""


class UnknownDepartmentError(Exception):
    """The department id does not exist."""


def get_connection():
    connection = sqlite3.connect(settings.DB_FILE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_tables():
    with closing(get_connection()) as connection, connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('viewer', 'hr', 'admin'))
            );
            CREATE TABLE IF NOT EXISTS departments (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL UNIQUE
            );
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                job_title TEXT NOT NULL,
                salary INTEGER NOT NULL CHECK (salary > 0),
                department_id INTEGER NOT NULL REFERENCES departments (id),
                joined_on TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
            );
            CREATE TABLE IF NOT EXISTS salary_history (
                id INTEGER PRIMARY KEY,
                employee_id INTEGER NOT NULL REFERENCES employees (id),
                old_salary INTEGER NOT NULL,
                new_salary INTEGER NOT NULL,
                changed_by TEXT NOT NULL,
                changed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """
        )


def _raise_for(error: sqlite3.IntegrityError):
    """Turn a constraint failure into one of this module's own errors."""
    message = str(error)
    if "UNIQUE" in message:
        raise DuplicateError(message.split(": ")[-1]) from None
    if "FOREIGN KEY" in message:
        raise UnknownDepartmentError("No such department") from None
    raise error


# ----- users -----

def create_user(username, password_hash, role):
    try:
        with closing(get_connection()) as connection, connection:
            cursor = connection.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (username, password_hash, role),
            )
            return cursor.lastrowid
    except sqlite3.IntegrityError as error:
        _raise_for(error)


def get_user(username):
    with closing(get_connection()) as connection:
        row = connection.execute(
            "SELECT id, username, password_hash, role FROM users WHERE username = ?",
            (username,),
        ).fetchone()
    return dict(row) if row else None


# ----- departments -----

def create_department(name):
    try:
        with closing(get_connection()) as connection, connection:
            return connection.execute(
                "INSERT INTO departments (name) VALUES (?)", (name,)
            ).lastrowid
    except sqlite3.IntegrityError as error:
        _raise_for(error)


def list_departments():
    """Return every department with the number of active employees in it."""
    with closing(get_connection()) as connection:
        rows = connection.execute(
            """
            SELECT d.id, d.name, COUNT(e.id) AS headcount
            FROM departments AS d
            LEFT JOIN employees AS e ON e.department_id = d.id AND e.is_active = 1
            GROUP BY d.id
            ORDER BY d.name
            """
        ).fetchall()
    return [dict(row) for row in rows]


# ----- employees -----

def create_employee(name, email, job_title, salary, department_id, joined_on):
    try:
        with closing(get_connection()) as connection, connection:
            return connection.execute(
                """
                INSERT INTO employees (name, email, job_title, salary, department_id, joined_on)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (name, email, job_title, salary, department_id, joined_on),
            ).lastrowid
    except sqlite3.IntegrityError as error:
        _raise_for(error)


def get_employee(employee_id):
    with closing(get_connection()) as connection:
        row = connection.execute(
            EMPLOYEE_SELECT + " WHERE e.id = ?", (employee_id,)
        ).fetchone()
    return dict(row) if row else None


def list_employees(department_id=None, search=None, include_inactive=False, limit=20, offset=0):
    """Return (employees on this page, total that match)."""
    conditions, values = [], []
    if not include_inactive:
        conditions.append("e.is_active = 1")
    if department_id is not None:
        conditions.append("e.department_id = ?")
        values.append(department_id)
    if search:
        conditions.append("(e.name LIKE ? OR e.job_title LIKE ?)")
        values.extend([f"%{search}%", f"%{search}%"])
    where = " WHERE " + " AND ".join(conditions) if conditions else ""
    with closing(get_connection()) as connection:
        total = connection.execute(
            "SELECT COUNT(*) FROM employees AS e" + where, values
        ).fetchone()[0]
        rows = connection.execute(
            EMPLOYEE_SELECT + where + " ORDER BY e.name LIMIT ? OFFSET ?",
            values + [limit, offset],
        ).fetchall()
    return [dict(row) for row in rows], total


def update_employee(employee_id, changes):
    """Change the allowed columns. Return True if the employee exists."""
    columns = [column for column in changes if column in EMPLOYEE_COLUMNS]
    try:
        with closing(get_connection()) as connection, connection:
            if columns:
                assignments = ", ".join(f"{column} = ?" for column in columns)
                connection.execute(
                    f"UPDATE employees SET {assignments} WHERE id = ?",
                    [changes[column] for column in columns] + [employee_id],
                )
            row = connection.execute(
                "SELECT id FROM employees WHERE id = ?", (employee_id,)
            ).fetchone()
    except sqlite3.IntegrityError as error:
        _raise_for(error)
    return row is not None


def deactivate_employee(employee_id):
    """Mark an employee as having left. Return True if one was changed."""
    with closing(get_connection()) as connection, connection:
        cursor = connection.execute(
            "UPDATE employees SET is_active = 0 WHERE id = ? AND is_active = 1",
            (employee_id,),
        )
        return cursor.rowcount == 1


def change_salary(employee_id, new_salary, changed_by):
    """Record the change and apply it, as one transaction.

    Return the old salary, or None if there is no such active employee.
    """
    with closing(get_connection()) as connection, connection:
        row = connection.execute(
            "SELECT salary FROM employees WHERE id = ? AND is_active = 1", (employee_id,)
        ).fetchone()
        if row is None:
            return None
        connection.execute(
            """
            INSERT INTO salary_history (employee_id, old_salary, new_salary, changed_by)
            VALUES (?, ?, ?, ?)
            """,
            (employee_id, row["salary"], new_salary, changed_by),
        )
        connection.execute(
            "UPDATE employees SET salary = ? WHERE id = ?", (new_salary, employee_id)
        )
        return row["salary"]


def salary_history(employee_id):
    with closing(get_connection()) as connection:
        rows = connection.execute(
            """
            SELECT old_salary, new_salary, changed_by, changed_at
            FROM salary_history WHERE employee_id = ? ORDER BY id
            """,
            (employee_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def payroll_summary():
    """Return headcount, total and average salary for each department."""
    with closing(get_connection()) as connection:
        rows = connection.execute(
            """
            SELECT d.name AS department,
                   COUNT(e.id) AS headcount,
                   COALESCE(SUM(e.salary), 0) AS total_salary,
                   COALESCE(ROUND(AVG(e.salary)), 0) AS average_salary
            FROM departments AS d
            LEFT JOIN employees AS e ON e.department_id = d.id AND e.is_active = 1
            GROUP BY d.id
            ORDER BY total_salary DESC, d.name
            """
        ).fetchall()
    return [dict(row) for row in rows]
