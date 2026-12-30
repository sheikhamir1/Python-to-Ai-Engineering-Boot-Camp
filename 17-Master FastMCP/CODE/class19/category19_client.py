"""Category 19 — CLI, Testing & Project Configuration: Test Client

This is the CLIENT companion to ``category19_todo_server.py``.

Problem:
    How do I inspect, run, test, and configure a FastMCP server?

What this script does:
    1. Connects *in-memory* to the todo server.
    2. Adds 3 todos, lists them, completes one, deletes one.
    3. Reads the todos://all resource.

Run it with:
    python category19_client.py
"""

from __future__ import annotations
import asyncio
import os
import sys
from fastmcp import Client

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from category19_todo_server import mcp, TODOS


async def main() -> None:
    # reset state
    TODOS.clear()

    async with Client(mcp) as client:
        print("=== 1. add_todo x3 ===")
        for text in ["buy milk", "write docs", "ship release"]:
            r = await client.call_tool("add_todo", {"text": text})
            print(f"  {r.data}")

        print("\n=== 2. list_todos ===")
        r = await client.call_tool("list_todos", {})
        print(f"  {r.data}")

        print("\n=== 3. complete_todo(2) ===")
        r = await client.call_tool("complete_todo", {"todo_id": 2})
        print(f"  {r.data}")

        print("\n=== 4. delete_todo(1) ===")
        r = await client.call_tool("delete_todo", {"todo_id": 1})
        print(f"  {r.data}")

        print("\n=== 5. list_todos after changes ===")
        r = await client.call_tool("list_todos", {})
        print(f"  {r.data}")

        print("\n=== 6. read resource todos://all ===")
        res = await client.read_resource("todos://all")
        print(f"  {res[0].text if hasattr(res[0], 'text') else res[0]}")


if __name__ == "__main__":
    asyncio.run(main())
