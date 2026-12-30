from typing import Literal
from src.state.schemas import ResearchState


# =============================================================================
# BOOK-WRITING ARCHITECTURE ROUTERS
# =============================================================================

def toc_approval_router(state: ResearchState) -> Literal["section_writer", "toc_generator", "__end__"]:
    """After TOC approval, decide whether to proceed to section writing,
    go back to TOC generator for revision, or end research."""
    status = state.get("toc_approval_status", "pending")
    if status == "approved":
        return "section_writer"
    elif status == "needs_update":
        return "toc_generator"
    else:  # "rejected" or any other
        return "__end__"


def section_writer_router(state: ResearchState) -> Literal["section_writer", "dedup_merge"]:
    """After writing a section, decide whether to write next section or go to dedup merge."""
    current_index = state.get("current_section_index", 0)
    toc = state.get("toc", [])
    if current_index < len(toc):
        return "section_writer"
    return "dedup_merge"


def write_section_router(state: ResearchState) -> Literal["write_section", "stitch_report"]:
    """After writing a leaf section, decide whether to write next leaf or stitch final report."""
    current_index = state.get("current_leaf_index", 0)
    leaf_nodes = state.get("outline_leaf_nodes", [])
    if current_index < len(leaf_nodes):
        return "write_section"
    return "stitch_report"
