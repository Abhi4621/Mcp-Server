"""FastMCP HTTP server exposing persistent SQLite task tools."""

import os
from typing import Literal
from uuid import uuid4

from fastmcp import FastMCP

from mcp_server_blueprint.database import (
    get_all_tasks,
    init_db,
    save_task,
    update_task_status_in_db,
)

mcp = FastMCP("MCP Server Blueprint")

TaskStatus = Literal["todo", "in_progress", "done"]


@mcp.tool(
    name="create_task",
    description="Create a new task and persist it to SQLite with initial status 'todo'.",
)
def create_task(
    title: str,
    priority: str = "medium",
    description: str = "",
) -> dict:
    """Create a task with a generated UUID and save it in the database."""
    cleaned_title = title.strip()
    if not cleaned_title:
        raise ValueError("Task title must not be empty.")

    init_db()
    task = {
        "task_id": str(uuid4()),
        "title": cleaned_title,
        "description": description,
        "priority": priority,
        "status": "todo",
    }
    return save_task(task)


@mcp.tool(
    name="list_tasks",
    description="Return all tasks currently stored in the SQLite database.",
)
def list_tasks() -> list[dict]:
    """Fetch all persisted tasks."""
    init_db()
    return get_all_tasks()


@mcp.tool(
    name="update_task_status",
    description="Update the status of an existing task by its task_id.",
)
def update_task_status(task_id: str, status: TaskStatus) -> dict:
    """Update a task's status to 'todo', 'in_progress', or 'done'."""
    init_db()
    return update_task_status_in_db(task_id, status)


def main() -> None:
    """Initialize SQLite storage and run the FastMCP HTTP server."""
    init_db()
    host = os.getenv("MCP_HOST", "127.0.0.1")
    port = int(os.getenv("MCP_PORT", "8000"))
    mcp.run(transport="http", host=host, port=port)


if __name__ == "__main__":
    main()
