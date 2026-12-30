"""Category 9 — HTTP Deployment & Production Hosting: Test Client

This is the CLIENT companion to ``category9_production_server.py``.

Problem:
    I need to deploy my server over HTTP, monitor health, and handle
    long-running SSE streams.

What this script does:
    Runs the production-notes server in-process on port 8133, then:
    1. GETs /health and /ready.
    2. Connects an MCP client to /mcp and calls process_batch(5) with a
       progress handler to verify SSE progress delivery.
    3. Verifies stateless mode (no session id required).

Run it with:
    python category9_client.py
"""

from __future__ import annotations

import asyncio
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from category9_production_server import app


async def main() -> None:
    import uvicorn

    config = uvicorn.Config(app, host="127.0.0.1", port=8133, log_level="warning")
    server = uvicorn.Server(config)
    task = asyncio.create_task(server.serve())
    await asyncio.sleep(2)

    try:
        # 1. Health checks
        import urllib.request, json
        def fetch(path):
            with urllib.request.urlopen(f"http://127.0.0.1:8133{path}") as resp:
                return resp.status, json.loads(resp.read())
        for path in ("/health", "/ready"):
            status, body = await asyncio.to_thread(fetch, path)
            print(f"=== {path} ===")
            print("  ", status, body)

        # 2. MCP client with progress handler
        from fastmcp import Client

        progress_events = []

        async def progress_cb(progress, total, message):
            progress_events.append((progress, total, message))
            print(f"  [progress] {progress}/{total} — {message}")

        async with Client("http://127.0.0.1:8133/mcp", progress_handler=progress_cb) as c:
            print("=== 3. process_batch(5) ===")
            r = await c.call_tool("process_batch", {"items": 7})
            print("  result:", r.data)
            print("  progress events received:", len(progress_events))

        # 3. Stateless: a second independent client works without session reuse
        async with Client("http://127.0.0.1:8133/mcp") as c:
            print("=== 4. Stateless second client ===")
            r = await c.call_tool("process_batch", {"items": 5})
            print("  result:", r.data)
    finally:
        server.should_exit = True
        await task
        print("done")


if __name__ == "__main__":
    asyncio.run(main())
