"""Category 4 — Server Lifecycle: Lifespans & Teardown: Test Client

This is the CLIENT companion to ``category4_lifespan_server.py``.

Problem:
    I need to initialize a database connection, load ML models, or set up
    credentials when the server starts, and clean up when it stops.

What this script does:
    1. Connects to the analysis server *in-memory* (no network).
    2. Lists tools (verifies the server started and lifespan ran).
    3. Calls ``pool_status`` to confirm the pool was opened by the lifespan.
    4. Calls ``analyze`` to exercise shared state from the lifespan context.
    5. Calls ``get_config`` to confirm config was loaded at startup.
    6. On client exit the server lifespan's ``finally`` blocks run (teardown),
       printing the cleanup messages.

Run it with:
    python category4_client.py
"""

from __future__ import annotations

import asyncio
import os
import sys

from fastmcp import Client

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from category4_lifespan_server import mcp


async def main() -> None:
    """Connect, verify lifespan setup, and exercise the analysis tools."""

    print("=== Connecting (lifespan setup runs now) ===")
    async with Client(mcp) as client:
        print("\n=== 1. List tools ===")
        tools = await client.list_tools()
        for tool in tools:
            print(f"  - {tool.name}")

        print("\n=== 2. Pool status (lifespan opened the pool) ===")
        status = await client.call_tool("pool_status", {})
        print(f"  {status.data}")

        print("\n=== 3. Analyse a dataset ===")
        result = await client.call_tool("analyze", {"dataset": "sales_q1"})
        print(f"  {result.data}")

        print("\n=== 4. Read config from lifespan ===")
        cfg = await client.call_tool("get_config", {})
        print(f"  {cfg.data}")

        print("\n=== 5. Read config resource ===")
        res = await client.read_resource("config://app")
        print(f"  {res[0].text if hasattr(res[0], 'text') else res[0]}")

    print("\n=== Client exited (lifespan teardown runs now) ===")


if __name__ == "__main__":
    asyncio.run(main())
