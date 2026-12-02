"""Example FastMCP Python client demonstrating tool discovery and calls."""

import asyncio
import os

from fastmcp import Client

DEFAULT_SERVER_URL = "http://127.0.0.1:8000/mcp"


async def run_demo(server_url: str | None = None) -> None:
    """Connect to the MCP server, discover tools, and exercise task CRUD."""
    url = server_url or os.getenv("MCP_SERVER_URL", DEFAULT_SERVER_URL)

    async with Client(url) as client:
        tools = await client.list_tools()
        print("Available tools:", [tool.name for tool in tools])

        created = await client.call_tool(
            "create_task",
            {
                "title": "Explore MCP Blueprint",
                "priority": "high",
                "description": "Verify end-to-end MCP tool calls against SQLite.",
            },
        )
        task = created.data
        print("Created:", task)

        updated = await client.call_tool(
            "update_task_status",
            {"task_id": task["task_id"], "status": "in_progress"},
        )
        print("Updated:", updated.data)

        all_tasks = await client.call_tool("list_tasks")
        print("All tasks:", all_tasks.data)


if __name__ == "__main__":
    asyncio.run(run_demo())
