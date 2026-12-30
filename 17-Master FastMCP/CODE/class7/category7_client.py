"""Category 7 — Versioning & API Evolution: Test Client

This is the CLIENT companion to ``category7_versioned_server.py``.

Problem:
    I need to serve two API versions from one codebase.  Clients should get
    the highest version by default but can pin to a specific version.

What this script does:
    1. Connects to the full (multi-version) server.
    2. Discovers available versions via ``tool.meta.fastmcp.versions``.
    3. Calls ``calculate`` with default (highest = v2.0).
    4. Pins to v1.0 explicitly.
    5. Pins to v2.0 with mode=mul.
    6. Reads versioned resource + prompt at specific versions.
    7. Connects to v1-only and v2-only filtered surfaces.

Run it with:
    python category7_client.py
"""

from __future__ import annotations

import asyncio
import os
import sys

from fastmcp import Client

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from category7_versioned_server import mcp, v1_only, v2_only


async def main() -> None:
    """Exercise versioning features end-to-end."""

    # === Full multi-version server ===
    async with Client(mcp) as client:
        print("=== 1. Version discovery ===")
        tools = await client.list_tools()
        calc = [t for t in tools if t.name == "calculate"][0]
        print(f"  calculate versions: {calc.meta.get('fastmcp', {}).get('versions')}")

        print("\n=== 2. Default (highest = v2.0) ===")
        r = await client.call_tool("calculate", {"a": 2, "b": 3})
        print(f"  2 + 3 = {r.data}")

        print("\n=== 3. Pin to v1.0 ===")
        r = await client.call_tool("calculate", {"a": 2, "b": 3}, version="1.0")
        print(f"  2 + 3 (v1) = {r.data}")

        print("\n=== 4. Pin to v2.0 with mode=mul ===")
        r = await client.call_tool("calculate", {"a": 2, "b": 3, "mode": "mul"}, version="2.0")
        print(f"  2 * 3 (v2) = {r.data}")

        print("\n=== 5. Versioned resource: v1.0 ===")
        res = await client.read_resource("config://calc", version="1.0")
        print(f"  {res[0].text if hasattr(res[0], 'text') else res[0]}")

        print("\n=== 6. Versioned resource: v2.0 ===")
        res = await client.read_resource("config://calc", version="2.0")
        print(f"  {res[0].text if hasattr(res[0], 'text') else res[0]}")

        print("\n=== 7. Versioned prompt: v1.0 ===")
        r = await client.get_prompt("calc_prompt", {"x": 5}, version="1.0")
        print(f"  {r.messages[0].content.text}")

        print("\n=== 8. Versioned prompt: v2.0 ===")
        r = await client.get_prompt("calc_prompt", {"x": 5, "mode": "mul"}, version="2.0")
        print(f"  {r.messages[0].content.text}")

    # === v1-only filtered surface ===
    async with Client(v1_only) as client:
        print("\n=== 9. v1-only surface ===")
        tools = await client.list_tools()
        calc = [t for t in tools if t.name == "calculate"][0]
        print(f"  calculate versions: {calc.meta.get('fastmcp', {}).get('versions')}")

    # === v2-only filtered surface ===
    async with Client(v2_only) as client:
        print("\n=== 10. v2-only surface ===")
        tools = await client.list_tools()
        calc = [t for t in tools if t.name == "calculate"][0]
        print(f"  calculate versions: {calc.meta.get('fastmcp', {}).get('versions')}")


if __name__ == "__main__":
    asyncio.run(main())
