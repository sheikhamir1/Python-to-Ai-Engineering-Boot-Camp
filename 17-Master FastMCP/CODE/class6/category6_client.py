"""Category 6 — Component Transformation: "API Gateway Server" Test Client

This is the CLIENT companion to ``category6_gateway_server.py``.

Problem:
    When I compose servers I get name conflicts.  I have hundreds of tools
    and can't send them all to the LLM.  How do I reshape the component
    surface?

What this script does:
    1. Connects to the gateway *in-memory*.
    2. Lists the (search-collapsed) tool surface.
    3. Searches for "billing" tools.
    4. Calls a renamed tool (``gw_billing_pay``).
    5. Calls a tool via the search transform's ``call_tool``.
    6. Unlocks admin tools for the session and verifies they appear.
    7. Exercises ResourcesAsTools (``list_resources`` / ``read_resource`` tools).
    8. Exercises PromptsAsTools (``list_prompts`` / ``get_prompt`` tools).

Run it with:
    python category6_client.py
"""

from __future__ import annotations

import asyncio
import os
import sys

from fastmcp import Client

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from category6_gateway_server import mcp


async def main() -> None:
    """Exercise the gateway's transforms end-to-end."""

    async with Client(mcp) as client:
        print("=== 1. Collapsed tool surface (RegexSearchTransform) ===")
        tools = await client.list_tools()
        for t in tools:
            print(f"  - {t.name}")

        print("\n=== 2. Search for billing tools ===")
        r = await client.call_tool("search_tools", {"pattern": "billing|gw"})
        names = [x["name"] for x in r.data] if isinstance(r.data, list) else r.data
        print(f"  {names}")

        print("\n=== 3. Call renamed tool: gw_billing_pay ===")
        r = await client.call_tool("gw_billing_pay", {"amount": 9.99})
        print(f"  {r.data}")

        print("\n=== 4. Call a tool via call_tool (stock) ===")
        r = await client.call_tool("call_tool", {"name": "gw_inventory_stock", "arguments": {"item": "widget"}})
        print(f"  {r.data}")

        print("\n=== 5. Unlock admin tools for this session ===")
        r = await client.call_tool("call_tool", {"name": "gw_unlock_admin", "arguments": {}})
        print(f"  {r.data}")

        print("\n=== 6. Search admin tools (now visible) ===")
        r = await client.call_tool("search_tools", {"pattern": "admin|reset|users"})
        names = [x["name"] for x in r.data] if isinstance(r.data, list) else r.data
        print(f"  {names}")

        print("\n=== 7. ResourcesAsTools: list_resources ===")
        r = await client.call_tool("list_resources", {})
        print(f"  {r.data}")

        print("\n=== 8. ResourcesAsTools: read_resource (billing://rates) ===")
        r = await client.call_tool("read_resource", {"uri": "billing://gw/billing/rates"})
        print(f"  {r.data}")

        print("\n=== 9. PromptsAsTools: list_prompts ===")
        r = await client.call_tool("list_prompts", {})
        print(f"  {r.data}")

        print("\n=== 10. PromptsAsTools: get_prompt ===")
        r = await client.call_tool("get_prompt", {"name": "gw_billing_billing_summary", "arguments": {"period": "Q1"}})
        print(f"  {r.data}")


if __name__ == "__main__":
    asyncio.run(main())
