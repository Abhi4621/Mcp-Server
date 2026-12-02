"""SQLite persistence layer for the MCP task manager."""

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "tasks.db"


def get_db_path() -> Path:
    """Resolve the SQLite database path from MCP_DB_PATH or default location."""
    override = os.getenv("MCP_DB_PATH")
    return Path(override) if override else DEFAULT_DB_PATH


@contextmanager
def _connect(db_path: Path | str | None = None) -> Iterator[sqlite3.Connection]:
    """Open a SQLite connection configured with row dicts and ensure cleanup."""
    resolved = Path(db_path) if db_path is not None else get_db_path()
    resolved.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(resolved)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db(db_path: Path | str | None = None) -> None:
    """Create the tasks table if it does not already exist."""
    with _connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                task_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                priority TEXT NOT NULL DEFAULT 'medium',
                status TEXT NOT NULL DEFAULT 'todo'
            )
            """
        )
        conn.commit()


def save_task(task: dict, db_path: Path | str | None = None) -> dict:
    """Insert a new task record into SQLite and return it."""
    with _connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO tasks (task_id, title, description, priority, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                task["task_id"],
                task["title"],
                task["description"],
                task["priority"],
                task["status"],
            ),
        )
        conn.commit()
    return task


def get_all_tasks(db_path: Path | str | None = None) -> list[dict]:
    """Return every task stored in SQLite."""
    with _connect(db_path) as conn:
        rows = conn.execute("SELECT * FROM tasks").fetchall()
    return [dict(row) for row in rows]


def update_task_status_in_db(
    task_id: str,
    status: str,
    db_path: Path | str | None = None,
) -> dict:
    """Update a task's status by ID and return the updated row or an error dict."""
    with _connect(db_path) as conn:
        conn.execute(
            "UPDATE tasks SET status = ? WHERE task_id = ?",
            (status, task_id),
        )
        conn.commit()
        record = conn.execute(
            "SELECT * FROM tasks WHERE task_id = ?",
            (task_id,),
        ).fetchone()

    if record is None:
        return {"error": f"Task not found: {task_id}"}
    return dict(record)
