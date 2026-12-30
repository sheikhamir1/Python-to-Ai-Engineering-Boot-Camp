"""Category 1 - FastMCP server exposing the email-triage graph as MCP tools."""

from __future__ import annotations

import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from fastmcp import FastMCP
except Exception:
    from fastmcp.server import FastMCP


from graph.category1_email_triage_graph import build_graph

mcp = FastMCP("EmailTriageMCP")

_graph = build_graph()


def _to_text(value):
    if isinstance(value, list):
        return "".join(
            (part.get("text", "") if isinstance(part, dict) else str(part)) for part in value
        )
    if value is None:
        return None
    return str(value)


def _serialize_state(state: dict) -> dict:
    """Convert LangChain message objects into JSON-serializable dicts."""
    out = {}
    for key, val in (state or {}).items():
        if key == "messages" and isinstance(val, list):
            out[key] = [
                {"type": getattr(m, "type", type(m).__name__), "content": getattr(m, "content", str(m))}
                for m in val
            ]
        else:
            out[key] = val
    return out


@mcp.tool
def triage_email(email_content: str, sender_email: str, email_id: str | None = None) -> dict:
    """Triage a customer support email."""
    thread_id = str(uuid.uuid4())
    eid = email_id or f"email-{uuid.uuid4().hex[:8]}"
    cfg = {"configurable": {"thread_id": thread_id}}
    result = _graph.invoke(
        {"email_content": email_content, "sender_email": sender_email, "email_id": eid},
        config=cfg,
    )
    interrupts = result.get("__interrupt__") if isinstance(result, dict) else None
    status = "interrupted" if interrupts else "completed"
    return {
        "thread_id": thread_id,
        "classification": result.get("classification") if isinstance(result, dict) else None,
        "draft_response": _to_text(result.get("draft_response") if isinstance(result, dict) else None),
        "status": status,
    }


@mcp.tool
def resume_triage(thread_id: str, approved: bool, edited_response: str | None = None) -> dict:
    """Resume an interrupted triage run with an approval decision."""
    from langgraph.types import Command

    cfg = {"configurable": {"thread_id": thread_id}}
    result = _graph.invoke(
        Command(resume={"approved": approved, "edited_response": edited_response}),
        config=cfg,
    )
    return {
        "thread_id": thread_id,
        "classification": result.get("classification") if isinstance(result, dict) else None,
        "draft_response": _to_text(result.get("draft_response") if isinstance(result, dict) else None),
        "status": "completed",
    }


@mcp.tool
def get_thread_state(thread_id: str) -> dict:
    """Return the latest checkpointed state for a thread."""
    cfg = {"configurable": {"thread_id": thread_id}}
    snap = _graph.get_state(cfg)
    if snap is None:
        return {"thread_id": thread_id, "state": None}
    return {"thread_id": thread_id, "state": _serialize_state(dict(snap.values or {}))}


@mcp.resource("state://{thread_id}")
def thread_state_resource(thread_id: str) -> dict:
    """Resource exposing a thread's latest state as JSON."""
    return get_thread_state(thread_id)


if __name__ == "__main__":
    mcp.run()
