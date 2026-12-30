"""Category 17 — Client API, Transports & Groups: "Multi-Server Agent Runner"

Problem:
    I need to connect to MCP servers from Python — local subprocesses,
    remote HTTP, in-memory for testing, or multiple servers at once.  How
    do I configure transports, handle notifications, and manage sessions?

This file is the CLIENT part (no separate server file needed for the
in-memory/HTTP pieces; a stdio server lives in
``category17_stdio_server.py``).

What this script demonstrates:
    1. In-memory client (FastMCP instance)
    2. stdio client (Path to a .py file)
    3. HTTP client (URL, in-process server via uvicorn)
    4. ClientGroup aggregating all three with namespaced tool names
    5. Callback handlers: progress, logging
    6. Response caching (cache=True)
    7. Protocol negotiation (mode="auto")
    8. Reading resources and prompts across transports

Run it with:
    python category17_multi_client.py
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

from fastmcp import Client, ClientGroup, FastMCP
from fastmcp.client.transports import StreamableHttpTransport

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# In-memory server
mem_server = FastMCP("mem-server")


@mem_server.tool()
def ping() -> str:
    """Return pong."""
    return "pong-mem"


@mem_server.resource("mem://info")
def mem_info() -> str:
    """In-memory server info."""
    return "mem-server v1"


# stdio server path
STDIO_PATH = Path(__file__).resolve().parent / "category17_stdio_server.py"


async def main() -> None:
    import uvicorn

    # --- HTTP server in-process ---
    from fastmcp import FastMCP as FM

    http_server = FM("http-server")

    @http_server.tool()
    def status() -> str:
        """HTTP server status."""
        return "ok-http"

    @http_server.custom_route("/health", methods=["GET"])
    async def health(request):
        from starlette.responses import JSONResponse

        return JSONResponse({"status": "ok"})

    app = http_server.http_app()
    config = uvicorn.Config(app, host="127.0.0.1", port=8170, log_level="warning")
    server = uvicorn.Server(config)
    task = asyncio.create_task(server.serve())
    await asyncio.sleep(2)

    try:
        # Callback handlers
        async def progress_cb(progress, total, message):
            print(f"  [progress] {progress}/{total} — {message}")

        async def log_cb(message):
            print(f"  [log] {getattr(message, 'data', message)}")

        # 1. In-memory client
        print("=== 1. In-memory client ===")
        async with Client(mem_server, log_handler=log_cb) as c:
            print("  ", (await c.call_tool("ping", {})).data)
            res = await c.read_resource("mem://info")
            print("  resource:", res[0].text if hasattr(res[0], "text") else res[0])

        # 2. stdio client
        print("\n=== 2. stdio client (Path) ===")
        async with Client(STDIO_PATH) as c:
            print("  ", (await c.call_tool("greet", {"name": "world"})).data)

        # 3. HTTP client
        print("\n=== 3. HTTP client (URL) ===")
        async with Client("http://127.0.0.1:8170/mcp", progress_handler=progress_cb) as c:
            print("  ", (await c.call_tool("status", {})).data)

        # 4. ClientGroup (all three)
        print("\n=== 4. ClientGroup (3 servers) ===")
        clients = {
            "mem": Client(mem_server),
            "stdio": Client(STDIO_PATH),
            "http": Client("http://127.0.0.1:8170/mcp"),
        }
        group = ClientGroup(clients)
        async with group:
            tools = await group.list_tools()
            print("  tools:", [t.name for t in tools])
            print("  mem_ping:", (await group.call_tool("mem_ping", {})).data)
            print("  stdio_greet:", (await group.call_tool("stdio_greet", {"name": "grp"})).data)
            print("  http_status:", (await group.call_tool("http_status", {})).data)

        # 5. Caching
        print("\n=== 5. Response caching ===")
        async with Client(mem_server, cache=True) as c:
            t0 = __import__("time").time()
            await c.list_tools()
            first = __import__("time").time() - t0
            t0 = __import__("time").time()
            await c.list_tools()
            second = __import__("time").time() - t0
            print(f"  first list_tools: {first:.4f}s, second (cached): {second:.4f}s")

        # 6. Protocol negotiation
        print("\n=== 6. Protocol negotiation (mode=auto) ===")
        async with Client(mem_server, mode="auto") as c:
            print("  connected with mode=auto")
    finally:
        server.should_exit = True
        await task
        print("done")


if __name__ == "__main__":
    asyncio.run(main())
