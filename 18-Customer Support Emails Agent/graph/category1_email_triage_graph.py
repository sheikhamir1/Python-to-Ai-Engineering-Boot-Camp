"""Category 1 - Customer Support Email Triage (Graph API).

This module builds the canonical email-triage graph used throughout Category 1.
It demonstrates the LangGraph Graph API end to end: state schema with reducers,
input/output/private schemas, nodes, conditional edges, ``Command`` routing,
``Send`` map-reduce, node caching, and human-in-the-loop interrupts.

The same problem is also implemented with the Functional API in
``category1_functional_workflow.py`` so the two styles can be compared.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Annotated, Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import AnyMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.types import Command, interrupt
from pydantic import BaseModel, Field

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

# ---------------------------------------------------------------------------
# LLM - Gemini 3.1 Flash Lite ONLY (see consistency rules).
# ---------------------------------------------------------------------------
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
llm = ChatGoogleGenerativeAI(model=GEMINI_MODEL, temperature=0)

# ---------------------------------------------------------------------------
# Structured output schemas
# ---------------------------------------------------------------------------
class EmailClassification(BaseModel):
    """Structured classification produced by the LLM for a customer email."""

    intent: Literal["question", "bug", "billing", "feature", "complex"] = Field(
        description="Primary intent of the email."
    )
    urgency: Literal["low", "medium", "high", "critical"] = Field(
        description="How urgent the email is."
    )
    topic: str = Field(description="Short topic label.")
    summary: str = Field(description="One-sentence summary of the email.")


structured_llm = llm.with_structured_output(EmailClassification)


# ---------------------------------------------------------------------------
# State schemas
# ---------------------------------------------------------------------------
class EmailAgentState(TypedDict):
    """Full internal state shared across all nodes of the graph."""

    email_content: str
    sender_email: str
    email_id: str
    classification: dict | None
    search_results: list[str] | None
    customer_history: dict | None
    draft_response: str | None
    messages: Annotated[list[AnyMessage], add_messages]


class InputState(TypedDict):
    """Public input schema - callers only provide these keys."""

    email_content: str
    sender_email: str
    email_id: str


class OutputState(TypedDict):
    """Public output schema - only the useful result is returned."""

    classification: dict | None
    draft_response: str | None


# ---------------------------------------------------------------------------
# Nodes
# ---------------------------------------------------------------------------
def read_email(state: EmailAgentState) -> dict:
    """Extract and parse the incoming email; record a processing message.

    Why (LangGraph concept): a node is a plain function taking the current state
    and returning a partial state update. Only the keys we return are touched;
    the rest are preserved by the (default) reducer.
    """
    return {
        "messages": [
            HumanMessage(content=f"Processing email {state['email_id']}: {state['email_content']}")
        ]
    }


def classify_intent(
    state: EmailAgentState,
) -> Command[Literal["search_documentation", "bug_tracking", "human_review", "draft_response"]]:
    """Use Gemini to classify intent + urgency, then route with ``Command``.

    Why (LangGraph concept): ``Command`` combines a state update and a routing
    decision in a single return, replacing a separate conditional edge. The
    return-type annotation lists every possible destination so the graph can be
    rendered and validated at compile time.
    """
    classification_prompt = (
        "Analyze this customer email and classify it.\n\n"
        f"Email: {state['email_content']}\n"
        f"From: {state['sender_email']}\n\n"
        "Provide intent, urgency, topic, and a one-sentence summary."
    )
    classification = structured_llm.invoke(classification_prompt)

    # Routing policy: billing/critical still draft a reply first (draft_response
    # then routes to human_review because urgency is high/critical); questions/
    # features -> doc search; bugs -> bug tracking; otherwise draft directly.

    if classification.intent in ("question", "feature"):
        goto = "search_documentation"
    elif classification.intent == "bug":
        goto = "bug_tracking"
    else:
        goto = "draft_response"

    return Command(
        update={"classification": classification.model_dump()},
        goto=goto,
    )


def search_documentation(state: EmailAgentState) -> Command[Literal["draft_response"]]:
    """Search the knowledge base (simulated) and store RAW results.

    Why (LangGraph concept): state should hold raw data, never formatted text.
    Formatting happens on-demand inside the node that needs it, so different
    nodes can format the same data differently and prompts can change without
    breaking the state schema.
    """
    classification = state.get("classification") or {}
    query = f"{classification.get('intent', '')} {classification.get('topic', '')}".strip()

    # Simulated search results (replace with a real retriever in production).
    search_results = [
        f"Doc hit for '{query}': reset password via Settings > Security",
        "Password must be at least 12 characters with mixed case and symbols",
        "Contact support if the reset email is not received within 5 minutes",
    ]
    return Command(update={"search_results": search_results}, goto="draft_response")


def bug_tracking(state: EmailAgentState) -> Command[Literal["draft_response"]]:
    """Create a bug ticket (simulated) and record its id in state."""
    ticket_id = f"BUG-{abs(hash(state.get('email_id', ''))) % 100000:05d}"
    return Command(
        update={"search_results": [f"Bug ticket {ticket_id} created in tracker"]},
        goto="draft_response",
    )


def draft_response(
    state: EmailAgentState,
) -> Command[Literal["human_review", "send_reply"]]:
    """Draft a reply using context assembled on-demand from raw state."""
    classification = state.get("classification") or {}

    context_sections: list[str] = []
    if state.get("search_results"):
        formatted_docs = "\n".join(f"- {d}" for d in state["search_results"])
        context_sections.append(f"Relevant documentation:\n{formatted_docs}")
    if state.get("customer_history"):
        context_sections.append(f"Customer tier: {state['customer_history'].get('tier', 'standard')}")

    draft_prompt = (
        "Draft a professional, helpful reply to this customer email.\n\n"
        f"Email: {state['email_content']}\n"
        f"Intent: {classification.get('intent', 'unknown')}\n"
        f"Urgency: {classification.get('urgency', 'medium')}\n\n"
        + "\n\n".join(context_sections)
        + "\n\nGuidelines: be professional, address the specific concern, use the docs when relevant."
    )
    response = llm.invoke(draft_prompt)

    # Gemini may return content as a list of parts; normalize to a plain string.
    content = response.content
    if isinstance(content, list):
        content = "".join(
            (part.get("text", "") if isinstance(part, dict) else str(part)) for part in content)

    needs_review = classification.get("urgency") in ("high", "critical") or classification.get(
        "intent"
    ) == "complex"
    
    goto = "human_review" if needs_review else "send_reply"
    return Command(update={"draft_response": content}, goto=goto)


def human_review(state: EmailAgentState) -> Command[Literal["send_reply", "__end__"]]:
    """Pause for human approval using ``interrupt()``.

    Why (LangGraph concept): ``interrupt()`` persists state and waits indefinitely
    for external input. The value passed to ``Command(resume=...)`` becomes the
    return value here. Code before ``interrupt()`` re-runs on resume, so keep it
    idempotent.
    """
    classification = state.get("classification") or {}
    draft_before = state.get("draft_response", "")
    decision = interrupt(
        {
            "email_id": state.get("email_id", ""),
            "original_email": state.get("email_content", ""),
            "draft_response": draft_before,
            "urgency": classification.get("urgency"),
            "intent": classification.get("intent"),
            "action": "Please review and approve/edit this response",
        }
    )

    if decision.get("approved"):
        edited = decision.get("edited_response") or draft_before or state.get("draft_response", "")
        if isinstance(edited, list):
            edited = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in edited)
        return Command(update={"draft_response": edited}, goto="send_reply")
    return Command(update={}, goto=END)


def send_reply(state: EmailAgentState) -> dict:
    """Final node: dispatch the approved reply (simulated)."""
    draft = state.get("draft_response") or ""
    if isinstance(draft, list):
        draft = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in draft)
    preview = draft
    print(f"[send_reply] thread={state.get('email_id')} -> {preview}...")
    return {}


# ---------------------------------------------------------------------------
# Graph factory
# ---------------------------------------------------------------------------
def build_graph(checkpointer=None):
    """Build and compile the email-triage graph.

    Args:
        checkpointer: Optional checkpointer. Defaults to ``InMemorySaver`` so the
            graph is always runnable offline. Pass a Postgres/Sqlite saver in
            production.

    Returns:
        A compiled LangGraph runnable.
    """
    if checkpointer is None:
        checkpointer = InMemorySaver()

    workflow = StateGraph(EmailAgentState, input_schema=InputState, output_schema=OutputState)

    workflow.add_node("read_email", read_email)
    workflow.add_node("classify_intent", classify_intent)
    workflow.add_node("search_documentation", search_documentation)
    workflow.add_node("bug_tracking", bug_tracking)
    workflow.add_node("draft_response", draft_response)
    workflow.add_node("human_review", human_review)
    workflow.add_node("send_reply", send_reply)

    workflow.add_edge(START, "read_email")
    workflow.add_edge("read_email", "classify_intent")
    workflow.add_edge("send_reply", END)

    return workflow.compile(checkpointer=checkpointer)


# Convenience singleton for in-memory use (tests, Streamlit, MCP in dev).
graph = build_graph()


if __name__ == "__main__":
    # Quick smoke test of a non-interrupting path (a "question" intent).
    import uuid

    cfg = {"configurable": {"thread_id": str(uuid.uuid4())}}
    result = graph.invoke(
        {
            "email_content": "How do I reset my password?",
            "sender_email": "user@example.com",
            "email_id": "demo-1",
        },
        config=cfg,
    )
    print("RESULT:", result)