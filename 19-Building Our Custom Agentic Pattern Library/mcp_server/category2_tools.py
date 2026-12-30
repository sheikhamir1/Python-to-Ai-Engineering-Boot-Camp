"""Category 2 - MCP tool provider (no graph imports; breaks circular imports)."""

from __future__ import annotations
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from fastmcp import FastMCP
except Exception:
    from fastmcp.server import FastMCP

mcp = FastMCP("WorkflowsMCP")


@mcp.tool
def add(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b


@mcp.tool
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


@mcp.tool
def divide(a: float, b: float) -> float:
    """Divide a by b."""
    if b == 0:
        return float("inf")
    return a / b


@mcp.tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email (approval handled by the calling agent)."""
    return f"Email queued for {to}: {subject}"
