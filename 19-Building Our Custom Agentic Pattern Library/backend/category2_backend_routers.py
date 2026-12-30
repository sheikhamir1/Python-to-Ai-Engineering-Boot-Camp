"""Category 2 - FastAPI routers."""

from __future__ import annotations
import uuid

from fastapi import APIRouter, Depends, HTTPException

from backend.category2_backend_deps import get_agent, get_graphs, new_thread_id
from backend.category2_backend_models import AgentRequest, AgentResponse, ResumeRequest, RunRequest, RunResponse

router = APIRouter(prefix="/api", tags=["workflows"])


@router.post("/run", response_model=RunResponse)
def run_pattern(req: RunRequest, graphs=Depends(get_graphs)):
    if req.pattern not in graphs:
        raise HTTPException(status_code=400, detail=f"unknown pattern {req.pattern}")
    thread_id = req.thread_id or new_thread_id()
    cfg = {"configurable": {"thread_id": thread_id}}
    g = graphs[req.pattern]
    if req.pattern == "router":
        inp = {"request": req.topic}
    else:
        inp = {"topic": req.topic}
    result = g.invoke(inp, config=cfg)
    safe = {}
    for k, v in (result or {}).items():
        if k == "messages":
            safe[k] = [getattr(m, "content", str(m)) for m in v] if isinstance(v, list) else str(v)
        else:
            safe[k] = v
    return RunResponse(pattern=req.pattern, thread_id=thread_id, result=safe)


@router.post("/agent", response_model=AgentResponse)
async def run_agent(req: AgentRequest, agent=Depends(get_agent)):
    thread_id = req.thread_id or new_thread_id()
    cfg = {"configurable": {"thread_id": thread_id}}
    result = await agent.ainvoke({"messages": [("user", req.message)]}, config=cfg)
    interrupts = result.get("__interrupt__") if isinstance(result, dict) else None
    if interrupts:
        return AgentResponse(thread_id=thread_id, answer="Paused for approval.", status="interrupted")
    msgs = result.get("messages", [])
    answer = getattr(msgs[-1], "content", str(msgs[-1])) if msgs else ""
    if isinstance(answer, list):
        answer = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in answer)
    return AgentResponse(thread_id=thread_id, answer=answer, status="completed")


@router.post("/agent/{thread_id}/resume", response_model=AgentResponse)
async def resume_agent(thread_id: str, req: ResumeRequest, agent=Depends(get_agent)):
    from langgraph.types import Command

    cfg = {"configurable": {"thread_id": thread_id}}
    result = await agent.ainvoke(Command(resume={"approved": req.approved, "edited_response": req.edited_response}), config=cfg)
    msgs = result.get("messages", []) if isinstance(result, dict) else []
    answer = getattr(msgs[-1], "content", str(msgs[-1])) if msgs else "done"
    if isinstance(answer, list):
        answer = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in answer)
    return AgentResponse(thread_id=thread_id, answer=answer, status="completed")
