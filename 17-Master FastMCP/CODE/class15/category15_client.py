from __future__ import annotations
import asyncio
from fastmcp import Client
from category15_report_studio_server import mcp

async def main():
    async with Client(mcp) as c:
        print("tools:", [t.name for t in await c.list_tools()])
        print("resources:", [r.uri for r in await c.list_resources()])
        r = await c.call_tool("show_map", {"location": "Mumbai"})
        print("show_map:", r.data)
        r = await c.call_tool("sales_data", {})
        print("sales_data:", r.data)
        res = await c.read_resource("ui://map-viewer/main")
        print("html length:", len(res[0].text))

asyncio.run(main())
