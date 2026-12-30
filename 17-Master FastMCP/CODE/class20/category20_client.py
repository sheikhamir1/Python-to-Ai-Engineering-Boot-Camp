"""Category 20 — Migration & Upgrade Guides: Test Client

This is the CLIENT companion to ``category20_migrated_server.py``.

Problem:
    I have existing MCP servers on FastMCP 2.x/3.x.  How do I migrate?

What this script does:
    1. Connects *in-memory* to the migrated (v4) server.
    2. Calls ``greet`` (ToolError handling).
    3. Calls ``remember_fact`` (new session state API).
    4. Calls ``summarize`` (direct LLM call replacing ctx.sample()).

Run it with:
    python category20_client.py
"""

from __future__ import annotations

import asyncio
import os
import sys

from fastmcp import Client

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from category20_migrated_server import mcp


async def main() -> None:
    async with Client(mcp) as client:
        print("=== 1. greet ===")
        r = await client.call_tool("greet", {"name": "Alice"})
        print(f"  {r.data}")

        print("\n=== 2. greet (empty -> ToolError) ===")
        try:
            r = await client.call_tool("greet", {"name": ""})
            print(f"  {r.data}")
        except Exception as e:
            print(f"  error: {type(e).__name__}: {str(e)[:60]}")

        print("\n=== 3. remember_fact (session state) ===")
        r = await client.call_tool("remember_fact", {"fact": "likes tea"})
        print(f"  {r.data}")

        print("\n=== 4. summarize (direct LLM call) ===")
        r = await client.call_tool("summarize", {"text": "FastMCP 4 removed ctx.sample and introduced session state, transforms, and providers."})
        print(f"  {r.data}")


if __name__ == "__main__":
    asyncio.run(main())
