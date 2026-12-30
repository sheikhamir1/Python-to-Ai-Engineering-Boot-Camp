"""Category 5 — Server Composition: Providers & Mounting: Test Client

This is the CLIENT companion to ``category5_orchestrator_server.py``.

Problem:
    My system has many focused servers.  How do I combine them into one
    server that clients connect to — and how do I source components from
    files or other MCP servers?

What this script does:
    1. Connects to the orchestrator *in-memory*.
    2. Lists all tools (shows namespaced + discovered components).
    3. Calls a weather tool (mounted server).
    4. Calls a db tool (proxied server).
    5. Calls a discovered tool (FileSystemProvider).
    6. Reads the weather cities resource (mounted server).
    7. Reads the skill resource (SkillsDirectoryProvider).
    8. Reads the discovered version resource.

Run it with:
    python category5_client.py
"""

from __future__ import annotations

import asyncio
import os
import sys

from fastmcp import Client

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from category5_orchestrator_server import mcp


async def main() -> None:
    """Exercise every provider wired into the orchestrator."""

    async with Client(mcp) as client:
        print("=== 1. List tools (namespaced + discovered) ===")
        tools = await client.list_tools()
        for t in tools:
            print(f"  - {t.name}")

        print("\n=== 2. Weather (mounted server) ===")
        r = await client.call_tool("weather_get_weather", {"city": "paris"})
        print(f"  {r.data}")

        print("\n=== 3. Database (proxied server) ===")
        r = await client.call_tool("db_query", {"sql": "SELECT 1"})
        print(f"  {r.data}")

        print("\n=== 4. Discovered stats (FileSystemProvider) ===")
        r = await client.call_tool("discovered_stats", {"values": [1.0, 2.0, 3.0, 4.0]})
        print(f"  {r.data}")

        print("\n=== 5. Orchestrator status ===")
        r = await client.call_tool("orchestrator_status", {})
        print(f"  {r.data}")

        print("\n=== 6. Weather cities resource (mounted) ===")
        res = await client.read_resource("weather://weather/cities")
        print(f"  {res[0].text if hasattr(res[0], 'text') else res[0]}")

        print("\n=== 7. Skill resource ===")
        res = await client.read_resource("skill://weather-summary/_manifest")
        print(f"  {res[0].text[:120] if hasattr(res[0], 'text') else res[0]}")

        print("\n=== 8. Discovered version resource ===")
        res = await client.read_resource("discovered://version")
        print(f"  {res[0].text if hasattr(res[0], 'text') else res[0]}")


if __name__ == "__main__":
    asyncio.run(main())
