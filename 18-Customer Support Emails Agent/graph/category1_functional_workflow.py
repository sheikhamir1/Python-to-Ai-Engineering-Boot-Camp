"""Category 1 - Customer Support Email Triage (Functional API).

The same email-triage problem as ``category1_email_triage_graph.py`` but built
with the Functional API (``@entrypoint`` + ``@task``). Compare the two files
to see when each style fits.
"""

from __future__ import annotations

import os
from pathlib import Path
import uuid
from typing import Any

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.func import entrypoint, task
from langgraph.types import  interrupt

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
llm = ChatGoogleGenerativeAI(model=GEMINI_MODEL, temperature=0)


@task
def classify_intent_task(email_content: str, sender_email: str) -> dict:
    """Classify the email with Gemini and return a dict (JSON-serializable)."""
    from pydantic import BaseModel, Field
    from typing import Literal

    class EmailClassification(BaseModel):
        intent: Literal["question", "bug", "billing", "feature", "complex"]
        urgency: Literal["low", "medium", "high", "critical"]
        topic: str
        summary: str

    structured = llm.with_structured_output(EmailClassification)

    result = structured.invoke(
        f"Analyze this customer email.\nEmail: {email_content}\nFrom: {sender_email}\n"
        "Provide intent, urgency, topic, summary."
    )
    return result.model_dump()


@task
def search_documentation_task(intent: str, topic: str) -> list[str]:
    """Simulated knowledge-base search (must be a task for checkpointing)."""
    return [
        f"Doc hit for '{intent} {topic}': reset password via Settings > Security",
        "Password must be at least 12 characters with mixed case and symbols",
    ]


@task
def draft_response_task(email_content: str, classification: dict, search_results: list[str]) -> str:
    """Draft a reply using context assembled on-demand."""
    context = "\n".join(f"- {d}" for d in search_results) if search_results else ""
    prompt = (
        "Draft a professional, helpful reply.\n\n"
        f"Email: {email_content}\n"
        f"Intent: {classification.get('intent')}\n"
        f"Urgency: {classification.get('urgency')}\n\n"
        f"Relevant docs:\n{context}"
    )
    content = llm.invoke(prompt).content
    if isinstance(content, list):
        content = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in content)
    return content


@entrypoint(checkpointer=InMemorySaver())
def email_triage_workflow(inputs: dict, *, previous: Any = None) -> dict:
    """Functional-API entrypoint for email triage.

    Side effects (LLM calls, search) live inside tasks so resumes skip
    completed work instead of re-running it.
    """
    email_content = inputs["email_content"]
    sender_email = inputs["sender_email"]
    email_id = inputs.get("email_id", str(uuid.uuid4()))

    classification = classify_intent_task(email_content, sender_email).result()

    search_results: list[str] = []
    if classification["intent"] in ("question", "feature"):
        search_results = search_documentation_task(
            classification["intent"], classification["topic"]
        ).result()
    elif classification["intent"] == "bug":
        search_results = [f"Bug ticket created for {email_id}"]

    draft = draft_response_task(email_content, classification, search_results).result()

    # Human-in-the-loop: pause for approval.
    needs_review = classification["urgency"] in ("high", "critical") or classification[
        "intent"
    ] == "complex"
    if needs_review:
        decision = interrupt(
            {
                "email_id": email_id,
                "draft_response": draft,
                "action": "Please review and approve/edit this response",
            }
        )
        if not decision.get("approved"):
            return {"email_id": email_id, "status": "rejected_by_human"}
        draft = decision.get("edited_response", draft)

    print(f"[send_reply] {email_id} -> {draft}...")
    return {
        "email_id": email_id,
        "classification": classification,
        "draft_response": draft,
        "status": "sent",
    }


# Re-export a ready-to-use checkpointer-backed instance handle.
workflow = email_triage_workflow


if __name__ == "__main__":
    cfg = {"configurable": {"thread_id": str(uuid.uuid4())}}
    out = email_triage_workflow.invoke(
        {
            "email_content": "How do I reset my password?",
            "sender_email": "user@example.com",
            "email_id": "demo-fn-1",
        },
        cfg,
    )
    print("RESULT:", out)