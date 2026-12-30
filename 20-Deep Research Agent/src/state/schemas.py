from typing import Annotated, List, Optional, Dict
from typing_extensions import TypedDict
from src.utils.checkpoint import generate_run_id
import operator

class ResearchState(TypedDict):
    """Shared state across the deep research LangGraph."""

    # =========================================================================
    # BASIC TOPIC INFO
    # =========================================================================
    topic: str
    run_id: str  # Unique ID for this research run (for checkpoint/resume)
    sections_per_topic: int  # User-specified number of sections for the report
    search_max_results: int  # Max Tavily results per section (dev/test override, default 5)

    # =========================================================================
    # TABLE OF CONTENTS (source of truth after user approval)
    # =========================================================================
    toc: List[dict]  # [{"title": str, "description": str, "order": int}, ...]
    toc_approval_status: str  # "pending", "approved", "rejected", "needs_update"
    toc_user_feedback: Optional[str]  # User feedback for TOC updates

    # =========================================================================
    # SECTION WRITING STATE (Phase 1: Atomic Claim Extraction)
    # =========================================================================
    current_section_index: int  # Which section we're currently writing
    section_contents: Annotated[List[str], operator.add]  # Accumulated section contents
    section_summaries: Annotated[List[str], operator.add]  # Section summaries for context

    # =========================================================================
    # PHASE 1: ATOMIC CLAIM EXTRACTION
    # =========================================================================
    atomic_blocks: Annotated[List[dict], operator.add]  # [{"claim":..., "source_id":..., "canonical_ref":..., "subtopic_label":..., "verbatim":..., "source_url":..., "source_title":...}, ...]

    # =========================================================================
    # PHASE 2: SEMANTIC DEDUPLICATION (Deduped blocks after merging)
    # =========================================================================
    deduped_blocks: List[dict]  # [{"claim":..., "verbatim":..., "all_source_urls":..., "merge_count":..., ...}, ...]

    # =========================================================================
    # PHASE 3: MASTER HIERARCHICAL OUTLINE + EVIDENCE BUCKETS
    # =========================================================================
    master_outline: List[dict]  # [{"id": str, "title": str, "description": str, "parent_id": str|None, "level": int, "order": int, "expected_word_count": int}, ...]
    evidence_buckets: Dict[str, List[str]]  # {outline_leaf_id: [atomic_block_index, ...], ...}
    outline_generation_complete: bool

    # =========================================================================
    # PHASE 4: ROLLING MEMORY FOR ITERATIVE SECTION WRITING
    # =========================================================================
    outline_leaf_nodes: List[dict]  # Filtered list of leaf nodes only
    current_leaf_index: int  # Which leaf node we're currently writing (0-based)
    completed_sections: List[dict]  # [{"leaf_id": str, "title": str, "content": str, "word_count": int}, ...]
    rolling_memory_summary: str  # 200-word recursive summary of completed chapters
    previous_section_tail: str  # Last 2 paragraphs of previous section for transition
    section_writing_complete: bool

    # =========================================================================
    # FINAL OUTPUT
    # =========================================================================
    final_report: Optional[str]
    model_in_use: Optional[str]
    research_phase: str  # "toc_planning", "toc_approved", "section_writing", "assembling", "done"


def initial_state(topic: str) -> ResearchState:
    """Construct a fresh ResearchState for a given research topic."""
    return ResearchState(
        topic=topic,
        run_id=generate_run_id(),
        sections_per_topic=5,  # Default: 5 sections (user can override)
        search_max_results=5,  # Default: 5 Tavily results per section
        # TOC fields
        toc=[],
        toc_approval_status="pending",
        toc_user_feedback=None,
        # Section writing fields
        current_section_index=0,
        section_contents=[],
        section_summaries=[],
        # Phase 1: Atomic claim extraction
        atomic_blocks=[],
        # Phase 2: Deduped blocks
        deduped_blocks=[],
        # Phase 3: Master Hierarchical Outline + Evidence Buckets
        master_outline=[],
        evidence_buckets={},
        outline_generation_complete=False,
        # Phase 4: Rolling Memory
        outline_leaf_nodes=[],
        current_leaf_index=0,
        completed_sections=[],
        rolling_memory_summary="",
        previous_section_tail="",
        section_writing_complete=False,
        # Final output
        final_report=None,
        model_in_use=None,
        research_phase="toc_planning",
    )


