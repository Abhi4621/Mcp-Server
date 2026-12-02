"""Tests for SQLite persistence and FastMCP task tools."""

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from mcp_server_blueprint.database import (
    get_all_tasks,
    init_db,
    save_task,
    update_task_status_in_db,
)
from mcp_server_blueprint.server import mcp


def test_database_crud(tmp_path):
    db_path = tmp_path / "tasks.db"
    init_db(db_path)

    assert get_all_tasks(db_path) == []

    created = save_task(
        {
            "task_id": "task-1",
            "title": "Write tests",
            "description": "Cover SQLite helpers",
            "priority": "high",
            "status": "todo",
        },
        db_path=db_path,
    )
    assert created["task_id"] == "task-1"

    rows = get_all_tasks(db_path)
    assert len(rows) == 1
    assert rows[0]["title"] == "Write tests"

    updated = update_task_status_in_db("task-1", "done", db_path=db_path)
    assert updated["status"] == "done"

    missing = update_task_status_in_db("nonexistent", "done", db_path=db_path)
    assert "error" in missing


@pytest.mark.asyncio
async def test_mcp_server_tools(tmp_path, monkeypatch):
    monkeypatch.setenv("MCP_DB_PATH", str(tmp_path / "mcp_tasks.db"))

    async with Client(mcp) as client:
        tools = await client.list_tools()
        tool_names = {tool.name for tool in tools}
        assert {"create_task", "list_tasks", "update_task_status"} <= tool_names

        created = await client.call_tool(
            "create_task",
            {
                "title": "Prepare MCP Demo",
                "priority": "high",
                "description": "Verify end-to-end tool execution",
            },
        )
        task = created.data
        assert task["title"] == "Prepare MCP Demo"
        assert task["status"] == "todo"
        assert task["priority"] == "high"

        updated = await client.call_tool(
            "update_task_status",
            {"task_id": task["task_id"], "status": "in_progress"},
        )
        assert updated.data["status"] == "in_progress"

        listed = await client.call_tool("list_tasks")
        assert len(listed.data) == 1
        assert listed.data[0]["task_id"] == task["task_id"]
        assert listed.data[0]["status"] == "in_progress"

        missing = await client.call_tool(
            "update_task_status",
            {"task_id": "missing-id", "status": "done"},
        )
        assert "error" in missing.data

        with pytest.raises(ToolError):
            await client.call_tool("create_task", {"title": "   "})
