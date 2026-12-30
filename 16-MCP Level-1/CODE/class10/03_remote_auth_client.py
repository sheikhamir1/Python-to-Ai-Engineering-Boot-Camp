r"""
Phase 5.3 — Remote MCP Client with Bearer Token Auth
====================================================
Protocol version: 2026-07-28

THEORY (from authorization tutorial)
-----------------------------------
Remote (HTTP) MCP servers use OAuth 2.1 / bearer tokens. The client:
  1. Connects to the server URL with Authorization: Bearer <token>.
  2. On 401, the SDK fetches the Protected Resource Metadata document
     (/.well-known/oauth-protected-resource) and discovers the auth server.
  3. With a valid token, calls tools normally.

This demo uses a static demo token (matching 02_remote_auth_server.py) so it
runs without Keycloak/Docker. Swap the httpx client for a real OAuth token
acquisition flow in production.

WHAT WE BUILD
-------------
A client that connects to the auth-protected server and calls add + multiply.

RUN (from repo root, shared .venv):
  Terminal 1 (start server):
      .venv\Scripts\python "Phase 5\02_remote_auth_server.py"
  Terminal 2 (run client):
      .venv\Scripts\python "Phase 5\03_remote_auth_client.py"
  Override token (must match server):
      $env:MCP_DEMO_TOKEN="my-secret"; .venv\Scripts\python "Phase 5\03_remote_auth_client.py"

RULES TO REMEMBER:
  - Python 3.10+; shared root .venv.
  - Auth applies to HTTP transport only; stdio servers use env creds.
  - Never log or commit tokens; use env vars / secret store.
  - Pass the token via an httpx client's headers (not in the URL).
"""

import asyncio
import os
import sys

import httpx2
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

TOKEN = os.getenv("MCP_DEMO_TOKEN", "demo-token-123")
URL = os.getenv("MCP_SERVER_URL", "http://localhost:3000")


async def main() -> None:
    http_client = httpx2.AsyncClient(headers={"Authorization": f"Bearer {TOKEN}"})
    async with streamable_http_client(URL, http_client=http_client) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("Connected. tools:", [t.name for t in tools.tools])

            r1 = await session.call_tool("add", {"a": 2, "b": 3})
            print("add(2,3):", r1.content[0].text if r1.content else r1)

            r2 = await session.call_tool("multiply", {"x": 4, "y": 5})
            print("multiply(4,5):", r2.content[0].text if r2.content else r2)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        print(f"Error: {e}")
        sys.exit(1)
