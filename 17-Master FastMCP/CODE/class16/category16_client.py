from __future__ import annotations
import asyncio
import os
import sys

from fastmcp import Client

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from category16_workflow_server import mcp


async def main() -> None:
    async with Client(mcp) as client:
        print("=== 1. Registered tools (entry points + backends) ===")
        tools = await client.list_tools()
        for t in tools:
            print(f"  - {t.name}")

        print("\n=== 2. deploy_status ===")
        r = await client.call_tool("deploy_status", {})
        print(f"  {r.data}")

        print("\n=== 3. Entry point: choose (returns PrefabApp) ===")
        r = await client.call_tool("choose", {"prompt": "Which environment?", "options": ["dev", "staging", "prod"]})
        print(f"  keys: {list(r.data.keys()) if isinstance(r.data, dict) else r.data}")

        print("\n=== 4. Entry point: request_approval ===")
        r = await client.call_tool("request_approval", {"summary": "Deploy v1.0 to prod"})
        print(f"  keys: {list(r.data.keys()) if isinstance(r.data, dict) else r.data}")

        print("\n=== 5. Entry point: collect_bugreport (FormInput) ===")
        r = await client.call_tool("collect_bugreport", {"prompt": "File a bug report"})
        print(f"  keys: {list(r.data.keys()) if isinstance(r.data, dict) else r.data}")


if __name__ == "__main__":
    asyncio.run(main())
