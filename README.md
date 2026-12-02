# MCP Server Blueprint

> A clean, standalone learning blueprint for building an HTTP MCP server with FastMCP, SQLite persistence, a Python MCP client, and an optional LangChain agent.

## Features

- **FastMCP HTTP Server** (`http://127.0.0.1:8000/mcp`) exposing task-management tools
- **SQLite Persistence** (`data/tasks.db`, overridable via `MCP_DB_PATH`)
- **FastMCP Python Client** demonstrating tool discovery and tool calls
- **Optional LangChain Agent** connecting to the MCP server via `MCPAdapter`
- **Automated Test Suite** using `pytest` and FastMCP's in-memory `Client`

## Architecture

```mermaid
flowchart LR
    Client["FastMCP Python Client / MCP Host"] <-->|"HTTP · /mcp"| Server["FastMCP Server"]
    Agent["Optional LangChain Agent"] <-->|"HTTP · /mcp"| Server
    Server --> Tools["Task Tools (create_task, list_tasks, update_task_status)"]
    Tools --> DB[("SQLite · data/tasks.db")]
```

## Available Tools

| Tool | Parameters | Behavior |
|---|---|---|
| `create_task` | `title` (required), `priority` (default `"medium"`), `description` (default `""`) | Creates a task with a UUID and status `"todo"`, then persists it to SQLite. |
| `list_tasks` | None | Returns all tasks currently stored in SQLite. |
| `update_task_status` | `task_id`, `status` (`"todo"`, `"in_progress"`, or `"done"`) | Updates the task's status and returns the updated record (or an error dict if not found). |

## Quick Start

### 1. Install Dependencies

Requires Python 3.12+ and [`uv`](https://docs.astral.sh/uv/getting-started/installation/).

```bash
uv sync
```

### 2. Start the MCP Server

```bash
uv run python -m mcp_server_blueprint.server
```

Or via the installed script entrypoint:

```bash
uv run mcp-server-blueprint
```

The server listens on `http://127.0.0.1:8000/mcp` by default (`MCP_HOST` and `MCP_PORT` can override the bind address).

### 3. Run the Python Client

In a second terminal while the server is running:

```bash
uv run python -m mcp_server_blueprint.client
```

### 4. Optional: Run the LangChain Agent

Copy `.env.example` to `.env` and add your `OPENAI_API_KEY`:

```bash
cp .env.example .env
```

Then run either interactive mode or a one-shot prompt:

```bash
uv run python -m mcp_server_blueprint.langchain_client
uv run python -m mcp_server_blueprint.langchain_client --prompt "List all tasks"
```

## Running Tests & Linting

```bash
uv run pytest
uv run ruff check .
```

## Project Structure

```text
mcp-server-blueprint/
├── .env.example
├── .gitignore
├── .mcp.json
├── .python-version
├── LICENSE
├── pyproject.toml
├── README.md
├── src/
│   └── mcp_server_blueprint/
│       ├── __init__.py
│       ├── client.py
│       ├── database.py
│       ├── langchain_client.py
│       └── server.py
└── tests/
    └── test_server.py
```

## License

MIT License — see [LICENSE](LICENSE).
