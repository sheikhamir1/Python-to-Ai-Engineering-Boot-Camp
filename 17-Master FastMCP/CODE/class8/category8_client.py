"""Category 8 — Authentication & Authorization: Test Client

This is the CLIENT companion to ``category8_secure_notes_server.py``.

Problem:
    My server runs over HTTP.  I need to verify who is calling and control
    what authenticated users can access.

What this script does:
    Runs the secure-notes server in-process via Uvicorn on port 8132, then:
    1. Connects as "user-tok" (alice) and calls whoami / add_note / list_notes.
    2. Connects as "admin-tok" (admin) and calls admin_stats + purge_notes.
    3. Connects as "svc-tok" (backup-bot) — read-only service account.
    4. Connects with no token — expects denial.
    5. Connects as user-tok and calls admin_stats — expects denial (role).

Run it with:
    python category8_client.py
"""

from __future__ import annotations

import asyncio
import os
import sys

from fastmcp import Client

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from category8_secure_notes_server import mcp


async def main() -> None:
    import uvicorn

    app = mcp.http_app()
    config = uvicorn.Config(app, host="127.0.0.1", port=8132, log_level="warning")
    server = uvicorn.Server(config)
    task = asyncio.create_task(server.serve())
    await asyncio.sleep(2)

    try:
        # 1. User (alice)
        MCP = "http://127.0.0.1:8132/mcp"
        async with Client(MCP, auth="user-tok") as c:
            print("=== 1. User (alice): whoami ===")
            print("  ", (await c.call_tool("whoami", {})).data)
            print("=== 2. User: add_note ===")
            print("  ", (await c.call_tool("add_note", {"text": "hello"})).data)
            print("=== 3. User: list_notes ===")
            print("  ", (await c.call_tool("list_notes", {})).data)
            print("=== 4. User: admin_stats (expect denial) ===")
            try:
                print("  ", (await c.call_tool("admin_stats", {})).data)
            except Exception as e:
                print("  DENIED:", type(e).__name__)

        # 2. Admin
        async with Client("http://127.0.0.1:8132/mcp", auth="admin-tok") as c:
            print("=== 5. Admin: admin_stats ===")
            print("  ", (await c.call_tool("admin_stats", {})).data)
            print("=== 6. Admin: purge_notes ===")
            print("  ", (await c.call_tool("purge_notes", {})).data)

        # 3. Service account
        async with Client("http://127.0.0.1:8132/mcp", auth="svc-tok") as c:
            print("=== 7. Service: whoami ===")
            print("  ", (await c.call_tool("whoami", {})).data)
            print("=== 8. Service: list_notes ===")
            print("  ", (await c.call_tool("list_notes", {})).data)

        # 4. No auth
        print("=== 9. No auth (expect denial) ===")
        try:
            async with Client("http://127.0.0.1:8132/mcp") as c:
                print("  ", (await c.call_tool("list_notes", {})).data)
        except Exception as e:
            print("  DENIED:", type(e).__name__)
    finally:
        server.should_exit = True
        await task
        print("done")


if __name__ == "__main__":
    asyncio.run(main())
