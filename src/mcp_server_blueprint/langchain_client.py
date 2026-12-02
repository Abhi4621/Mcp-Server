"""Optional LangChain agent connected to the MCP task server."""

import argparse
import asyncio
import os
from uuid import uuid4

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.mcp import MCPAdapter
from langchain.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()

DEFAULT_SERVER_URL = "http://127.0.0.1:8000/mcp"
DEFAULT_MODEL = "gpt-4o-mini"
SYSTEM_PROMPT = "You are a helpful task management assistant."


def _print_tool_calls(messages: list) -> None:
    """Print any tool invocations made during an agent run."""
    for message in messages:
        for tool_call in getattr(message, "tool_calls", []):
            print("Tool called:", tool_call["name"])
            print("Arguments:", tool_call["args"])


async def run_once(prompt: str, server_url: str, model: str) -> None:
    """Run a single prompt against the MCP-backed LangChain agent."""
    adapter = MCPAdapter(server_url)
    async with adapter:
        tools = await adapter.list_tools()
        agent = create_agent(
            model=model,
            tools=tools,
            system_prompt=SYSTEM_PROMPT,
        )
        result = await agent.ainvoke({"messages": [HumanMessage(content=prompt)]})
        _print_tool_calls(result["messages"])
        print(result["messages"][-1].content)


async def run_interactive(server_url: str, model: str) -> None:
    """Start a multi-turn interactive chat loop with conversation memory."""
    adapter = MCPAdapter(server_url)
    async with adapter:
        tools = await adapter.list_tools()
        agent = create_agent(
            model=model,
            tools=tools,
            system_prompt=SYSTEM_PROMPT,
            checkpointer=InMemorySaver(),
        )
        config = {"configurable": {"thread_id": str(uuid4())}}

        while True:
            user_input = input("Ask a task question (or 'q' to quit):\n").strip()
            if user_input.lower() == "q":
                break
            if not user_input:
                continue

            result = await agent.ainvoke(
                {"messages": [HumanMessage(content=user_input)]},
                config=config,
            )
            print(result["messages"][-1].content)


def main() -> None:
    """Parse CLI flags and launch either one-shot or interactive agent mode."""
    parser = argparse.ArgumentParser(description="LangChain MCP task client")
    parser.add_argument("--prompt", help="Run a single prompt instead of interactive mode")
    args = parser.parse_args()

    server_url = os.getenv("MCP_SERVER_URL", DEFAULT_SERVER_URL)
    model = os.getenv("OPENAI_MODEL", DEFAULT_MODEL)

    if args.prompt:
        asyncio.run(run_once(args.prompt, server_url, model))
    else:
        asyncio.run(run_interactive(server_url, model))


if __name__ == "__main__":
    main()
