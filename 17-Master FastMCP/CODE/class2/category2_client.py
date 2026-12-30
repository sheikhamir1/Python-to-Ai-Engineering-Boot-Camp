from __future__ import annotations
"""Category 2 — The Three Core Components: Test Client

This is the CLIENT companion to ``category2_dashboard_server.py``.

Problem:
    What are tools, resources, and prompts — the three pillar types in MCP —
    and how do I define each one in FastMCP?

What this script does:
    1. Connects to the dashboard server *in-memory* (no network).
    2. Lists and calls tools (demonstrating dict + dataclass return types).
    3. Lists and reads resources (static + template + index).
    4. Lists and renders prompts (multi-message).

Run it with:
    python category2_client.py
"""


import asyncio
import json

from fastmcp import Client
from category2_dashboard_server import mcp

async def main() -> None:
    """Exercise every tool, resource, and prompt in the dashboard server."""

    async with Client(mcp) as client:
        # === TOOLS ===
        print("=== 1. List tools ===")
        tools = await client.list_tools()
        for tool in tools:
            hints = []
            if tool.annotations:
                ann = tool.annotations
                if isinstance(ann, dict):
                    if ann.get("readOnlyHint"):
                        hints.append("read-only")
                    if ann.get("destructiveHint"):
                        hints.append("destructive")
                else:
                    if getattr(ann, "read_only_hint", False):
                        hints.append("read-only")
                    if getattr(ann, "destructive_hint", False):
                        hints.append("destructive")
            hint_str = f" [{', '.join(hints)}]" if hints else ""
            print(f"  - {tool.name}{hint_str}")

        print("\n=== 2. Call tool: calculate (dataclass return) ===")
        result = await client.call_tool("calculate", {"a": 10, "b": 3, "op": "div"})
        print(f"  Structured data: {result.data}")

        print("\n=== 3. Call tool: calculate (error handling) ===")
        try:
            result = await client.call_tool("calculate", {"a": 1, "b": 0, "op": "div"})
            print(f"  Result: {result.data}")
        except Exception as exc:
            print(f"  Error (expected): {exc}")

        # === RESOURCES ===
        print("\n=== 4. List resource templates ===")
        templates = await client.list_resource_templates()
        for t in templates:
            print(f"  - {t.uri_template}")

        print("\n=== 5. List static resources ===")
        resources = await client.list_resources()
        for r in resources:
            print(f"  - {r.uri} ({r.mime_type})")

        print("\n=== 6. Read resource: config://app ===")
        res = await client.read_resource("config://app")
        print(f"  Data: {res[0].text}")

        print("\n=== 7. Read resource: system://platform ===")
        res = await client.read_resource("system://platform")
        print(f"  Platform: {res[0].text}")

        print("\n=== 8. Read resource: system:// (index) ===")
        res = await client.read_resource("system://")
        data = json.loads(res[0].text)
        print(f"  Available keys: {data['keys']}")

        # === PROMPTS ===
        print("\n=== 9. List prompts ===")
        prompts = await client.list_prompts()
        for p in prompts:
            print(f"  - {p.name}: {p.description.splitlines()[0] if p.description else ''}")

        print("\n=== 10. Get prompt: analysis_request ===")
        result = await client.get_prompt("analysis_request", {"topic": "FastMCP", "depth": 4})
        for i, msg in enumerate(result.messages):
            print(f"  [{i}] role={msg.role}")
            print(f"      content={msg.content.text}...")


if __name__ == "__main__":
    asyncio.run(main())
