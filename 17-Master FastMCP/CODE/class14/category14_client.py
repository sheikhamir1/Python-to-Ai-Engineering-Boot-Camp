from __future__ import annotations
import asyncio
from fastmcp import Client
from category14_team_directory_server import mcp

async def main():
    async with Client(mcp) as c:
        print("tools:", [t.name for t in await c.list_tools()])
        r = await c.call_tool("team_directory", {})
        print("result type:", type(r.data))
        print("backend list_employees:", (await c.call_tool("list_employees", {})).data)
        print("backend add_employee:", (await c.call_tool("add_employee", {"data": {"name":"Eve","department":"Sales","salary":70000}})).data)
        print("backend dept_counts:", (await c.call_tool("department_counts", {})).data)

asyncio.run(main())
