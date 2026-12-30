"""Category 2 - FastAPI dependencies."""

from __future__ import annotations

import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from graph.category2_workflows_graph import PATTERNS, build_all
from graph.category2_arithmetic_agent_graph import agent as agent_graph

_graphs = None
_agent = agent_graph


def get_graphs():
    global _graphs
    if _graphs is None:
        _graphs = build_all()
    return _graphs


def get_agent():
    return _agent


def new_thread_id() -> str:
    return str(uuid.uuid4())
