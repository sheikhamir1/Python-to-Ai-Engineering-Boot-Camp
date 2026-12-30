r"""
Phase 4 (Practical Lab) — Spec Features via MCP SDK
===================================================
Protocol version: 2026-07-28

THEORY (from official spec, Phase 4)

What is MCP Stateless, Progress-Notifications, Subscribe-Notify 
-----------------------------------
This lab demonstrates BASE-PROTOCOL spec features in working code. 
1. STATELESSNESS
   MCP is stateless: every request carries its own protocol version + capabilities
   in `_meta`. The server never infers context from prior requests or from the
   connection identity. Shared state (TASKS, TOOL_REGISTRY) is referenced by
   explicit IDs the client passes per request — never by connection/session.

2. PROGRESS NOTIFICATIONS (notifications/progress)
   A long-running tool reports progress. The client opts in by sending a
   `progressToken` in `_meta`; the server emits notifications/progress with
   {progress, total, message}. With no token, report_progress is a no-op.
   Example (this file): slow_compute() calls ctx.report_progress(i, seconds, ...).

3. SUBSCRIBE AND NOTIFY (subscriptions/listen)
   The client opens a long-lived `subscriptions/listen` stream naming the
   notification types it wants (e.g. toolsListChanged: true). The server pushes
   matching notifications tagged with a subscriptionId. Stream state is scoped
   to the request; if the channel drops, the client re-issues the request.
   Example: add_tool() calls ctx.notify_tools_changed() -> client receives
   ToolsListChanged and refreshes tools/list.

4. RESOURCES (direct + template)
   - Direct resource: fixed URI, e.g. lab://status
   - Resource template: URI with params, e.g. lab://task/{task_id}
   Resources are read-only context the host can pull (application-controlled).

5. PROMPTS
   Reusable templates with arguments, e.g. plan_task(goal). User-controlled.

6. CONTEXT INJECTION
   Tool functions declare a `ctx: Context` parameter; the SDK injects the
   request context (session, protocol_version, request_id, meta, ...). It is
   excluded from the tool's inputSchema automatically. Use ctx to report
   progress, notify changes, elicit input, log, etc.

WHAT WE BUILD
-------------
A small MCP server exposing:
  - slow_compute(seconds)   -> long-running tool with progress notifications
  - confirm_action(action)   -> simple ack tool (MRTR wire-level is in spec MD)
  - add_tool(name)          -> dynamically registers a tool name + notifies subscribers
  - resource lab://status    -> direct resource
  - resource lab://task/{id}-> template resource
  - prompt plan_task(goal)   -> prompt template

LOGGING RULES (same as Phase 3):
  - stdio transport: NEVER print() to stdout (corrupts JSON-RPC). Use logging
    (writes to stderr). logging.basicConfig(stream=sys.stderr) is set below.

RUN (from repo root, shared .venv):
  Server alone (blocks on stdin):
      .venv\Scripts\python "Phase 4\01_protocol_lab_server.py"
  Client (spawns server itself):
      .venv\Scripts\python "Phase 4\02_protocol_lab_client.py" "Phase 4\01_protocol_lab_server.py"
  Inspector:
      npx @modelcontextprotocol/inspector --cli .venv\Scripts\python "Phase 4\01_protocol_lab_server.py" --protocol-era modern --method tools/list

RULES TO REMEMBER:
  - Python 3.10+; shared root .venv; no per-phase venvs.
  - NEVER print() in a stdio server.
  - Context param must be typed as mcp.server.mcpserver.context.Context (not Optional)
    and placed so non-default params follow — SDK injects it and excludes it
    from inputSchema.
  - State that spans requests must be keyed by explicit IDs, not connection identity.
"""

import asyncio
import logging
from typing import Any

from mcp.server import MCPServer
from mcp.server.mcpserver.context import Context
from mcp.types import TextContent

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, stream=__import__("sys").stderr)

mcp = MCPServer("protocol-lab", version="1.0.0")

# ---------------------------------------------------------------------------
# State shared across requests (referenced by explicit IDs, NOT connection state)
# ---------------------------------------------------------------------------
TASKS: dict[str, dict[str, Any]] = {}
TOOL_REGISTRY: list[str] = ["slow_compute", "confirm_action"]


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------
@mcp.tool()
async def slow_compute(ctx: Context, seconds: int = 5) -> str:
    """Long-running tool emitting progress notifications.

    Demonstrates progress pattern: ctx.report_progress(i, total, message).
    The client opts in via progressToken in _meta; without it, report_progress
    is a no-op. Cancellation (notifications/cancelled) is handled by the SDK
    cancelling the in-flight task; keep work in await points so cancellation
    can take effect.
    """
    logger.info("slow_compute start seconds=%s", seconds)
    for i in range(1, seconds + 1):
        await asyncio.sleep(1)
        if ctx is not None:
            await ctx.report_progress(i, seconds, f"step {i}/{seconds}")
    return f"Done: computed for {seconds}s"


@mcp.tool()
async def confirm_action(ctx: Context, action: str) -> str:
    """Tool demonstrating MRTR (Multi Round-Trip Request).

    First call returns InputRequiredResult(input_requests=..., request_state=...).
    The client fulfills the elicitation and retries with input_responses +
    request_state. On retry, ctx.input_responses is populated and we return
    the final result. This is the wire-level MRTR pattern (no back-channel).
    """
    # Retry path: client sent back input_responses.
    if ctx.input_responses:
        for key, resp in ctx.input_responses.items():
            if getattr(resp, "action", None) == "accept":
                data = getattr(resp, "content", None) or {}
                if data.get("confirm"):
                    return f"Action '{action}' confirmed and executed."
        return f"Action '{action}' declined/cancelled."

    # First call: ask for confirmation via an elicitation input request.
    from mcp.types import ElicitRequest, ElicitRequestFormParams, InputRequiredResult

    return InputRequiredResult(
        input_requests={
            "confirm": ElicitRequest(
                params=ElicitRequestFormParams(
                    mode="form",
                    message=f"Confirm action '{action}'?",
                    requested_schema={
                        "type": "object",
                        "properties": {"confirm": {"type": "boolean"}},
                        "required": ["confirm"],
                    },
                )
            )
        },
        request_state=action,
    )


@mcp.tool()
async def add_tool(ctx: Context, name: str) -> str:
    """Dynamically add a tool name to registry and notify subscribers.

    Demonstrates: notifications/tools/list_changed via listChanged capability.
    """
    if name not in TOOL_REGISTRY:
        TOOL_REGISTRY.append(name)
    await ctx.notify_tools_changed()
    return f"Added '{name}'. Registry now: {TOOL_REGISTRY}"


# ---------------------------------------------------------------------------
# Resources (direct + template) with subscription support
# ---------------------------------------------------------------------------
@mcp.resource("lab://status")
async def status_resource() -> str:
    """Direct resource showing server status (read-only context)."""
    return f"tools={TOOL_REGISTRY}\ntasks={list(TASKS.keys())}"


@mcp.resource("lab://task/{task_id}")
async def task_resource(task_id: str) -> str:
    """Resource template for a task by id."""
    t = TASKS.get(task_id)
    if not t:
        return f"Task {task_id} not found"
    return f"Task {task_id}: {t}"


# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------
@mcp.prompt()
async def plan_task(goal: str) -> str:
    """Prompt template for planning a task."""
    return f"Plan steps to achieve: {goal}. Use available tools."


# ---------------------------------------------------------------------------
# Capability: enable listChanged for tools so notifications work
# ---------------------------------------------------------------------------
# (MCPServer default may already; ensure via settings if available)
try:
    mcp.settings.tools_list_changed = True
except Exception:  # noqa: BLE001
    pass


if __name__ == "__main__":
    logger.info("Protocol-lab MCP server starting on stdio...")
    mcp.run(transport="stdio")
