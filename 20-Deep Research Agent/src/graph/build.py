import os
from typing import Literal

# --- LangSmith Tracing Setup ---
# Must be set before any langchain/langgraph imports
if os.getenv("LANGSMITH_TRACING", "false").lower() == "true":
    os.environ["LANGSMITH_TRACING"] = "true"
    if os.getenv("LANGSMITH_API_KEY"):
        os.environ["LANGSMITH_API_KEY"] = os.getenv("LANGSMITH_API_KEY")
    if os.getenv("LANGSMITH_PROJECT"):
        os.environ["LANGSMITH_PROJECT"] = os.getenv("LANGSMITH_PROJECT")

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

# Optional checkpointers (may not be installed)
try:
    from langgraph.checkpoint.sqlite import SqliteSaver
    _HAS_SQLITE = True
except ImportError:
    _HAS_SQLITE = False

try:
    from langgraph.checkpoint.postgres import PostgresSaver
    _HAS_POSTGRES = True
except ImportError:
    _HAS_POSTGRES = False

from src.state.schemas import ResearchState, initial_state
from src.graph.nodes import (
    toc_generator_node, toc_approval_node,
    section_writer_node, dedup_merge_node,
    generate_outline_node, map_evidence_node,
    write_section_node, stitch_report_node,
)
from src.graph.edges import toc_approval_router, section_writer_router, write_section_router
from src.utils.logger import log


def _build_checkpointer(checkpointer_type: Literal["memory", "sqlite", "postgres"], db_path: str = "./checkpoints.db"):
    """Build a checkpointer based on configuration."""
    if checkpointer_type == "sqlite":
        if not _HAS_SQLITE:
            log("SqliteSaver not available, falling back to MemorySaver", "WARN")
            return MemorySaver()
        return SqliteSaver.from_conn_string(db_path)
    elif checkpointer_type == "postgres":
        if not _HAS_POSTGRES:
            log("PostgresSaver not available, falling back to MemorySaver", "WARN")
            return MemorySaver()
        return PostgresSaver.from_conn_string(os.getenv("CHECKPOINTER_DB_URL", ""))
    else:
        return MemorySaver()


def build_graph():
    """Build and compile the deep research LangGraph with book-writing architecture.

    Book-writing flow:
      START -> toc_generator_node -> toc_approval_node
                                       -> (approve) section_writer_node
                                       -> (needs_update) toc_generator_node (with feedback)
                                       -> (reject) END
      section_writer_node -> (more sections) section_writer_node (next section)
                           -> (all done) dedup_merge -> generate_outline -> map_evidence -> write_section -> stitch_report -> END

    """
    builder = StateGraph(ResearchState)

    # =========================================================================
    # BOOK-WRITING ARCHITECTURE NODES
    # =========================================================================
    builder.add_node("toc_generator", toc_generator_node)
    builder.add_node("toc_approval", toc_approval_node)
    builder.add_node("section_writer", section_writer_node)
    builder.add_node("dedup_merge", dedup_merge_node)
    builder.add_node("generate_outline", generate_outline_node)
    builder.add_node("map_evidence", map_evidence_node)
    builder.add_node("write_section", write_section_node)
    builder.add_node("stitch_report", stitch_report_node)

    # =========================================================================
    # BOOK-WRITING FLOW (new)
    # =========================================================================
    builder.add_edge(START, "toc_generator")
    builder.add_edge("toc_generator", "toc_approval")
    # toc_approval uses conditional edge for human-in-the-loop routing
    builder.add_conditional_edges(
        "toc_approval",
        toc_approval_router,
        {
            "section_writer": "section_writer",
            "toc_generator": "toc_generator",
            "__end__": END,
        },
    )
    # section_writer uses conditional edge for looping (atomic extraction)
    builder.add_conditional_edges(
        "section_writer",
        section_writer_router,
        {
            "section_writer": "section_writer",
            "dedup_merge": "dedup_merge",
        },
    )
    builder.add_edge("dedup_merge", "generate_outline")
    builder.add_edge("generate_outline", "map_evidence")
    # write_section uses conditional edge for looping (iterative leaf sections)
    builder.add_conditional_edges(
        "write_section",
        write_section_router,
        {
            "write_section": "write_section",
            "stitch_report": "stitch_report",
        },
    )
    builder.add_edge("map_evidence", "write_section")
    builder.add_edge("stitch_report", END)

    # Read checkpointer config from environment
    checkpointer_type = os.getenv("CHECKPOINTER_TYPE", "memory").lower()
    db_path = os.getenv("CHECKPOINTER_DB_PATH", "./checkpoints.db")
    checkpointer = _build_checkpointer(checkpointer_type, db_path)

    graph = builder.compile(checkpointer=checkpointer)
    log(f"Graph compiled with checkpointer: {checkpointer_type}")
    return graph


graph = build_graph()

__all__ = ["graph", "build_graph", "initial_state"]
