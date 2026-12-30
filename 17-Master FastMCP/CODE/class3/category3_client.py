"""Category 3 — Context, Logging & Progress: Test Client

This is the CLIENT companion to ``category3_pipeline_server.py``.

Problem:
    My tools need to log progress, report how far along a long operation is,
    read other resources mid-execution, or request user input.  How do I
    access MCP protocol features inside a function?

What this script does:
    1. Connects to the pipeline server *in-memory* (no network).
    2. Registers **three callbacks**:
       - ``log_handler``    — receives server log messages
       - ``progress_handler`` — receives progress updates
       - ``elicitation_handler`` — answers user-confirmation prompts
    3. Calls the ``run_pipeline`` tool and waits for completion.

Run it with:
    python category3_client.py
"""

from __future__ import annotations

import asyncio
import os
import sys
from fastmcp import Client

# Ensure we can import the server module when run from this directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from category3_pipeline_server import mcp


# ------------------------------------------------------------------
# Callback handlers
# ------------------------------------------------------------------

async def progress_cb(progress: float, total: float | None, message: str | None) -> None:
    """Log progress notifications received from the server.

    The MCP protocol sends a ``progress`` notification for every call to
    ``ctx.report_progress`` inside a tool.  The client can choose how to
    display these — here we print a formatted message.
    """
    pct = ""
    if total is not None and total > 0:
        pct = f" ({progress / total * 100:.0f}%)"
    print(f"  [progress] {progress}/{total}{pct} — {message}")


async def log_cb(message) -> None:
    """Route server log messages to the client's stdout.

    The ``message`` parameter is a ``LoggingMessageNotificationParams``
    with fields: ``level``, ``logger``, ``data``.
    """
    level = getattr(message, "level", "info")
    data = getattr(message, "data", "")
    print(f"  [log:{level}] {data}")


async def elicitation_cb(message: str, response_type: type | None, params, ctx):
    """Auto-accept all elicitation requests from the server.

    When the server calls ``ctx.elicit(...)``, the MCP protocol sends an
    ``elicitation/create`` request to the client.  The ``elicitation_handler``
    registered at client construction time receives the request and returns
    a response.  Here we simply return ``True`` (accept) for boolean
    confirmation prompts.

    Note: ``response_type`` on the client side is the dynamic class produced
    by FastMCP's schema-to-type conversion (``json_schema_to_type``), not the
    original Python type (``bool``).  For scalar elicitation types the MCP
    schema always wraps the value in a ``{"value": ...}`` object, so we
    return that dict directly.

    Args:
        message: The human-readable question from the server.
        response_type: The expected type (a dynamic class, not the original).
        params: Raw elicitation request params.
        ctx: The client request context.
    """
    print(f"\n  [elicitation] Server asks: {message}")
    if response_type is not None:
        # For scalar types (bool, int, str, etc.), the MCP schema wraps the
        # value in a "value" field, so we return {"value": True}.
        return {"value": True}
    return {}


async def main() -> None:
    """Connect, register handlers, and run the pipeline tool end-to-end."""

    # The three callback handlers are passed to the Client constructor.
    # FastMCP wires them into the underlying MCP session automatically.
    async with Client(
        mcp,
        log_handler=log_cb,
        progress_handler=progress_cb,
        elicitation_handler=elicitation_cb,
        mode="legacy",
    ) as client:
        print("=== Running pipeline tool ===")
        result = await client.call_tool("run_pipeline", {"dataset": "sales_q1"})
        print(f"\n=== Pipeline result ===")
        print(f"  Committed: {result.data['committed']}")
        print(f"  Stages: {result.data['stages']}")


if __name__ == "__main__":
    asyncio.run(main())
