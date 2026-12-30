"""Category 13 — Session & Request State: Test Client

This is the CLIENT companion to ``category13_stateful_server.py``.

Problem:
    The modern MCP protocol is stateless.  How do I persist state across
    requests, and store per-request data shared between middleware and
    handlers?

What this script does (runs server in-process on port 8136):
    1. Request state: whoami (middleware sets request_id, tool reads it).
    2. UserSession: alice remembers facts, recalls them.
    3. UserSession isolation: bob's facts are separate from alice's.
    4. SessionId: create_cart -> add_item -> view_cart -> end_cart.
    5. InvalidSession: using a made-up id is rejected.

Run it with:
    python category13_client.py
"""

from __future__ import annotations

import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from category13_stateful_server import mcp


async def main() -> None:
    import uvicorn

    app = mcp.http_app()
    config = uvicorn.Config(app, host="127.0.0.1", port=8136, log_level="warning")
    server = uvicorn.Server(config)
    task = asyncio.create_task(server.serve())
    await asyncio.sleep(0.5)

    try:
        from fastmcp import Client

        # 1. Request state
        async with Client("http://127.0.0.1:8136/mcp", auth="alice-tok") as c:
            print("=== 1. whoami (request state from middleware) ===")
            print("  ", (await c.call_tool("whoami", {})).data)

        # 2. UserSession: alice remembers
        async with Client("http://127.0.0.1:8136/mcp", auth="alice-tok") as c:
            print("\n=== 2. alice remember + recall ===")
            print("  ", (await c.call_tool("remember", {"fact": "likes tea"})).data)
            print("  ", (await c.call_tool("remember", {"fact": "lives in Mumbai"})).data)
            print("  recall:", (await c.call_tool("recall", {})).data)

        # 3. UserSession isolation: bob
        async with Client("http://127.0.0.1:8136/mcp", auth="bob-tok") as c:
            print("\n=== 3. bob recall (should be empty) ===")
            print("  ", (await c.call_tool("recall", {})).data)
            print("  ", (await c.call_tool("remember", {"fact": "likes coffee"})).data)

        # 4. SessionId cart
        async with Client("http://127.0.0.1:8136/mcp", auth="alice-tok") as c:
            print("\n=== 4. create_cart + add_item + view_cart ===")
            cart_id = (await c.call_tool("create_cart", {})).data
            print("  cart_id:", cart_id)
            print("  ", (await c.call_tool("add_item", {"session_id": cart_id, "item": "apple", "qty": 2})).data)
            print("  ", (await c.call_tool("add_item", {"session_id": cart_id, "item": "banana", "qty": 1})).data)
            print("  view:", (await c.call_tool("view_cart", {"session_id": cart_id})).data)
            print("  end:", (await c.call_tool("end_cart", {"session_id": cart_id})).data)

        # 5. InvalidSession
        async with Client("http://127.0.0.1:8136/mcp", auth="alice-tok") as c:
            print("\n=== 5. InvalidSession (fake id) ===")
            try:
                print("  ", (await c.call_tool("view_cart", {"session_id": "not-a-real-id"})).data)
            except Exception as e:
                print("  DENIED:", type(e).__name__)
    finally:
        server.should_exit = True
        await task
        print("done")


if __name__ == "__main__":
    asyncio.run(main())
