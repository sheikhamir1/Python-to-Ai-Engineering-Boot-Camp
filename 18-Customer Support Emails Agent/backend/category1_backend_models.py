"""Category 1 - FastAPI Pydantic models for the email-triage backend."""

from __future__ import annotations
from typing import Literal
from pydantic import BaseModel, Field


class TriageRequest(BaseModel):
    """Input payload for triaging a single customer email."""

    email_content: str = Field(..., min_length=5, description="Raw email body.")
    sender_email: str = Field(..., description="Sender email address.")
    email_id: str | None = Field(default=None, description="Optional stable id; generated if omitted.")
    thread_id: str | None = Field(default=None, description="Thread id for checkpointing; generated if omitted.")


class Classification(BaseModel):
    intent: Literal["question", "bug", "billing", "feature", "complex"]
    urgency: Literal["low", "medium", "high", "critical"]
    topic: str
    summary: str


class TriageResponse(BaseModel):
    """Result of a triage run (may be interrupted)."""

    thread_id: str
    classification: dict | None = None
    draft_response: str | None = None
    status: str = "completed"  # completed | interrupted | rejected


class ResumeRequest(BaseModel):
    """Payload to resume an interrupted run."""

    approved: bool
    edited_response: str | None = None


class ThreadStateResponse(BaseModel):
    thread_id: str
    state: dict
