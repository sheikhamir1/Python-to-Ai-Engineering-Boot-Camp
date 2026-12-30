"""Category 2 - FastMCP server exposing workflow patterns + MCP tools."""

from __future__ import annotations
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp_server.category2_tools import mcp

# Register workflow pattern tool (needs workflows_graph, no cycle).
from graph.category2_workflows_graph import PATTERNS, build_all

_graphs = build_all()


@mcp.tool
def run_pattern(pattern: str, topic: str) -> dict:
    """Run one of the 5 workflow patterns: prompt_chain, parallel, router, orchestrator, evaluator."""
    if pattern not in _graphs:
        return {"error": f"unknown pattern {pattern}"}
    thread_id = str(uuid.uuid4())
    cfg = {"configurable": {"thread_id": thread_id}}
    g = _graphs[pattern]
    if pattern == "router":
        inp = {"request": topic}
    else:
        inp = {"topic": topic}
    result = g.invoke(inp, config=cfg)
    safe = {}
    for k, v in (result or {}).items():
        if k == "messages":
            safe[k] = [getattr(m, "content", str(m)) for m in v] if isinstance(v, list) else str(v)
        else:
            safe[k] = v
    return {"pattern": pattern, "thread_id": thread_id, "result": safe}


if __name__ == "__main__":
    mcp.run()
