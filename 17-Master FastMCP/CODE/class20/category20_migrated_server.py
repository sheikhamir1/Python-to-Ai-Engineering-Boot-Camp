"""Category 20 — Migration & Upgrade Guides: Migrated Server (v4 style)

Problem:
    I have existing MCP servers built on FastMCP 2.x/3.x or the bare MCP
    SDK.  How do I migrate to FastMCP 4?

This file shows the "after" — a FastMCP 4 server using the new patterns:
    - Direct LLM call (replacing removed ctx.sample())
    - Guard pattern (replacing ctx.sample_step())
    - Session state (UserSession)
    - ToolError from fastmcp.exceptions
    - Annotations on tools

(See category20_migration_guide.md for the full before/after notes.)

Run it with:
    fastmcp run category20_migrated_server.py
"""

from __future__ import annotations

import os
from typing import Annotated, Any

from dotenv import load_dotenv
from fastmcp import Context, FastMCP
from fastmcp.exceptions import ToolError

load_dotenv()

mcp = FastMCP("migrated-server")


@mcp.tool(annotations={"readOnlyHint": True})
def greet(name: Annotated[str, "Name to greet"]) -> str:
    """Greet a user (simple tool, unchanged in v4).

    Args:
        name: The name to greet.

    Returns:
        A greeting string.
    """
    if not name:
        raise ToolError("name must not be empty")
    return f"Hello, {name}!"


@mcp.tool()
async def summarize(text: Annotated[str, "Text to summarize"], ctx: Context) -> str:
    """Summarize text using an LLM (replaces removed ctx.sample()).

    In FastMCP 3, you'd call ``ctx.sample(prompt)`` to ask the caller's
    model.  In v4 that's removed.  The replacement is to call the LLM
    directly (Gemini here) using credentials from ``.env``.

    Args:
        text: The text to summarize.
        ctx: The MCP ``Context`` (injected).

    Returns:
        A short summary.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return f"(no API key) echo: {text[:60]}"
    import google.generativeai as genai

    model_name = (os.getenv("GEMINI_MODEL") or "gemini-2.5-flash").strip('"')
    genai.configure(api_key=api_key)

    def _gen():
        model = genai.GenerativeModel(model_name)
        return model.generate_content(f"Summarize in Three sentence: {text}")

    resp = await ctx.report_progress(progress=1, total=2, message="calling LLM") or None
    import asyncio

    result = await asyncio.to_thread(_gen)
    return result.text.strip()


FACTS: list[str] = []

@mcp.tool()
def remember_fact(fact: Annotated[str, "Fact to remember"]) -> str:
    """Store a fact (state storage; in production use UserSession or
    SessionId for per-user/per-session isolation).

    Args:
        fact: The fact to store.

    Returns:
        Confirmation.
    """
    FACTS.append(fact)
    return f"remembered: {fact}"


if __name__ == "__main__":
    mcp.run()
