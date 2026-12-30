"""Category 18 — AI SDK & Agent Integration: Notes Server

Problem:
    I want to connect my FastMCP server to GPT, Claude, Gemini, or a
    Pydantic AI agent.  How do I bridge FastMCP with the AI ecosystem?

This file is a SERVER part (notes).  It exposes note-taking tools that a
Pydantic AI agent will call.

Run it with:
    fastmcp run category18_notes_server.py
"""

from __future__ import annotations
from typing import Annotated
from fastmcp import FastMCP

mcp = FastMCP("notes-server")
NOTES: list[str] = []


@mcp.tool()
def add_note(text: Annotated[str, "Note text"]) -> str:
    """Add a note and return confirmation.

    Args:
        text: The note text.

    Returns:
        Confirmation string.
    """
    NOTES.append(text)
    return f"added: {text}"


@mcp.tool()
def list_notes() -> list[str]:
    """Return all stored notes."""
    return list(NOTES)


if __name__ == "__main__":
    mcp.run()
