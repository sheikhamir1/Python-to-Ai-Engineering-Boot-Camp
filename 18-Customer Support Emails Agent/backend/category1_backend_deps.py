"""Category 1 - FastAPI dependencies: graph instance + helpers."""

from __future__ import annotations

import os
import sys
import uuid

# Make the graph package importable when running from the project root.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from graph.category1_email_triage_graph import build_graph 

# A single shared in-memory graph for dev. Swap for a Postgres-backed one in prod.
_graph = build_graph()


def get_graph():
    """Dependency provider for the compiled LangGraph runnable."""
    return _graph


def new_thread_id() -> str:
    return str(uuid.uuid4())


def resume_value(approved: bool, edited_response: str | None) -> dict:
    return {"approved": approved, "edited_response": edited_response}
