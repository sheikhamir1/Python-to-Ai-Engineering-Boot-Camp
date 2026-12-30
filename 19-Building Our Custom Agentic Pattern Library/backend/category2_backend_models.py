"""Category 2 - FastAPI Pydantic models."""

from __future__ import annotations
from typing import Literal
from pydantic import BaseModel, Field


class RunRequest(BaseModel):
    pattern: Literal["prompt_chain", "parallel", "router", "orchestrator", "evaluator"] = "router"
    topic: str = Field(..., description="Topic / request text.")
    thread_id: str | None = None


class RunResponse(BaseModel):
    pattern: str
    thread_id: str
    result: dict


class AgentRequest(BaseModel):
    message: str = Field(..., description="User message to the arithmetic agent.")
    thread_id: str | None = None


class AgentResponse(BaseModel):
    thread_id: str
    answer: str
    status: str = "completed"


class ResumeRequest(BaseModel):
    approved: bool
    edited_response: str | None = None
