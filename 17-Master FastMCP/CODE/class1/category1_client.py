from __future__ import annotations

"""Category 1 - Getting Started & Installation: Test Client

This is the CLIENT companion to ``category1_echo_server.py``.

Problem:
    I've never used MCP before. How do I install FastMCP, launch a server,
    connect a client, and verify it works end-to-end?

What this script does:
    1. Imports the server module so it can connect *in-memory* (no network).
    2. Lists all available tools, resources, and prompts.
    3. Calls the ``echo`` tool and prints the result.
    4. Reads the ``greeting://World`` resource and prints the result.

Run it with:
    python category1_client.py
"""

"""
concrete resources
@mcp.resource("config://app")
def get_config() -> str:
    return "Application configuration"

@mcp.resource("data://users")
def get_users() -> str:
    return "User data"
"""

import asyncio
from fastmcp import Client
from category1_echo_server import mcp

async def main() -> None:
    """Connect to the echo-server and exercise every component."""

    async with Client(mcp) as client:
        print("=== 1. List tools ===")
        tools = await client.list_tools()
        for tool in tools:
            print(f"  - {tool.name}: {tool.description.splitlines()[0] if tool.description else ''}")

        print("\n=== 2. Call tool: echo ===")
        result = await client.call_tool("echo", {"text": "Hello, MCP!"})
        print(f"  Result: {result.data}")

        print("\n=== 3. List resources ===")
        resources = await client.list_resources()
        templates = await client.list_resource_templates()
        for t in templates:
            print(f"  - {t.uri_template}")
        for uri in resources:
            print(f"  - {uri.uri}")

        print("\n=== 4. Read resource: greeting://World ===")
        resource = await client.read_resource("greeting://World")
        print(f"  Result: {resource[0].text}")

        print("\n=== 5. List prompts ===")
        prompts = await client.list_prompts()
        if prompts:
            for p in prompts:
                print(f"  - {p.name}")
        else:
            print("  (no prompts – this is expected)")


if __name__ == "__main__":
    asyncio.run(main())
