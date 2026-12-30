"""Category 1 - FastAPI routers exposing the email-triage graph."""

from __future__ import annotations
import uuid
from fastapi import APIRouter, Depends, HTTPException

from backend.category1_backend_deps import get_graph, new_thread_id, resume_value
from backend.category1_backend_models import (
    ResumeRequest,
    ThreadStateResponse,
    TriageRequest,
    TriageResponse,
)


def _to_text(value):
    """Coerce a LangChain content value (str or list of parts) to a plain string."""
    if isinstance(value, list):
        return "".join(
            (part.get("text", "") if isinstance(part, dict) else str(part)) for part in value
        )
    if value is None:
        return None
    return str(value)


def _serialize_state(state: dict) -> dict:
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


router = APIRouter(prefix="/api", tags=["triage"])


@router.post("/triage", response_model=TriageResponse)
def triage(req: TriageRequest, graph=Depends(get_graph)):
    """Run the triage graph for a single email."""
    thread_id = req.thread_id or new_thread_id()
    email_id = req.email_id or f"email-{uuid.uuid4().hex[:8]}"
    cfg = {"configurable": {"thread_id": thread_id}}

    result = graph.invoke(
        {
            "email_content": req.email_content,
            "sender_email": req.sender_email,
            "email_id": email_id,
        },
        config=cfg,
    )

    interrupts = result.get("__interrupt__") if isinstance(result, dict) else None
    if interrupts:
        return TriageResponse(
            thread_id=thread_id,
            classification=result.get("classification"),
            draft_response=_to_text(result.get("draft_response")),
            status="interrupted",
        )

    return TriageResponse(
        thread_id=thread_id,
        classification=result.get("classification"),
        draft_response=_to_text(result.get("draft_response")),
        status="completed",
    )


@router.post("/triage/{thread_id}/resume", response_model=TriageResponse)
def resume(thread_id: str, req: ResumeRequest, graph=Depends(get_graph)):
    """Resume an interrupted run with an approval decision."""
    from langgraph.types import Command

    cfg = {"configurable": {"thread_id": thread_id}}
    result = graph.invoke(
        Command(resume=resume_value(req.approved, req.edited_response)),
        config=cfg,
    )
    return TriageResponse(
        thread_id=thread_id,
        classification=result.get("classification") if isinstance(result, dict) else None,
        draft_response=_to_text(result.get("draft_response") if isinstance(result, dict) else None),
        status="completed",
    )


@router.get("/threads/{thread_id}", response_model=ThreadStateResponse)
def get_thread(thread_id: str, graph=Depends(get_graph)):
    """Return the latest checkpointed state for a thread."""
    cfg = {"configurable": {"thread_id": thread_id}}
    snap = graph.get_state(cfg)
    if snap is None:
        raise HTTPException(status_code=404, detail="thread not found")
    return ThreadStateResponse(thread_id=thread_id, state=_serialize_state(dict(snap.values or {})))
