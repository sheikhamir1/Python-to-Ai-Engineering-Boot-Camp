"""
Write Section Node - Phase 4: Iterative Section Writing with Rolling Memory.

Writes one leaf section at a time using:
- m_global: Master outline + recursive summary of completed chapters
- m_local: Last 2 paragraphs of previous section (transition anchor)
- evidence_bucket: Full verbatim deduped blocks assigned to this leaf node only

RAM-optimized: Sections are written to disk as individual .md files.
Only metadata (title, word_count, file_path) kept in state.
All sections are assembled into ONE final file by stitch_report_node.
"""
import gc
import os
from typing import List, Dict, Any
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai.chat_models import ChatGoogleGenerativeAI
from src.state.schemas import ResearchState
from src.prompts.research_prompts import (
    SECTION_WRITER_ROLLING_SYSTEM_PROMPT,
    SECTION_WRITER_ROLLING_USER_PROMPT,
)
from src.graph.nodes.utils import _llm_with_fallback
from src.utils.checkpoint import save_checkpoint
from src.utils.logger import (
    log,
    log_process_start,
    log_process_end,
    log_state_change,
    log_error,
)


def _get_section_file_path(run_id: str, leaf_id: str) -> str:
    """Get the file path for a section's markdown file."""
    output_dir = os.path.join("output", run_id, "sections")
    os.makedirs(output_dir, exist_ok=True)
    safe_leaf_id = leaf_id.replace("/", "_").replace("\\", "_")
    return os.path.join(output_dir, f"{safe_leaf_id}.md")


def _write_section_to_file(file_path: str, section_title: str, content: str, sources: list) -> None:
    """Write section content to markdown file."""
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(f"## {section_title}\n\n")
        f.write(content)
        f.write("\n\n---\n\n**Sources:**\n")
        for src in sources:
            f.write(f"- {src}\n")


def _extract_tail_paragraphs_from_file(file_path: str, n: int = 2) -> str:
    """Extract last n paragraphs from section file for m_local transition anchor."""
    if not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
    return "\n\n".join(paragraphs[-n:]) if paragraphs else ""


def _build_rolling_summary(completed_sections: List[dict], master_outline: List[dict]) -> str:
    """Build a 200-word recursive summary of completed chapters for m_global."""
    if not completed_sections:
        return "No sections completed yet. Starting from the beginning."

    chapters: Dict[str, List[dict]] = {}
    for sec in completed_sections:
        leaf_id = sec.get("leaf_id", "")
        parent_id = ""
        for node in master_outline:
            if node.get("id") == leaf_id:
                parent_id = node.get("parent_id", "")
                break
        chapter_id = parent_id or leaf_id
        if chapter_id not in chapters:
            chapters[chapter_id] = []
        chapters[chapter_id].append(sec)

    summary_parts = []
    for chapter_id, sections in chapters.items():
        chapter_title = ""
        for node in master_outline:
            if node.get("id") == chapter_id:
                chapter_title = node.get("title", "Unknown Chapter")
                break
        if not chapter_title:
            chapter_title = chapter_id

        section_titles = [s.get("title", "Untitled") for s in sections]
        total_words = sum(s.get("word_count", 0) for s in sections)

        summary_parts.append(
            f"Chapter '{chapter_title}': {len(sections)} sections completed "
            f"({total_words} words). Sections: {', '.join(section_titles)}."
        )

    summary = " ".join(summary_parts)
    words = summary.split()
    if len(words) > 200:
        summary = " ".join(words[:200]) + "..."

    return summary


def write_section_node(state: ResearchState) -> dict:
    """Phase 4: Write one leaf section with rolling memory.

    Sections are written to disk as individual .md files.
    Only metadata (title, word_count, file_path) kept in state.
    """
    log_process_start(
        "write_section_node",
        f"leaf_index={state.get('current_leaf_index', 0)}, completed={len(state.get('completed_sections', []))}",
    )

    # --- CHECKPOINT: Skip if all sections already written ---
    run_id = state.get("run_id", "unknown")
    outline_leaf_nodes = state.get("outline_leaf_nodes", [])
    current_index = state.get("current_leaf_index", 0)
    if current_index >= len(outline_leaf_nodes) and len(outline_leaf_nodes) > 0:
        log(f"Write Section: SKIPPED (all {len(outline_leaf_nodes)} sections already written)", "STEP")
        return state

    master_outline = state.get("master_outline", [])
    outline_leaf_nodes = state.get("outline_leaf_nodes", [])
    current_index = state.get("current_leaf_index", 0)
    completed_sections = state.get("completed_sections", [])
    topic = state["topic"]
    deduped_blocks = state.get("deduped_blocks", [])
    evidence_buckets = state.get("evidence_buckets", {})

    if not outline_leaf_nodes:
        leaf_nodes = [n for n in master_outline if n.get("is_leaf")]
        leaf_nodes.sort(key=lambda n: n.get("order", 0))
        outline_leaf_nodes = leaf_nodes
        log(f"Write Section: initialized {len(outline_leaf_nodes)} leaf nodes", "STEP")

    total_leaves = len(outline_leaf_nodes)

    if current_index >= total_leaves:
        log(f"Write Section: all {total_leaves} leaf sections written", "RESULT")
        log_state_change("section_writing_complete", False, True)
        return {
            **state,
            "section_writing_complete": True,
            "research_phase": "stitching",
        }

    leaf = outline_leaf_nodes[current_index]
    leaf_id = leaf.get("id", "")
    section_title = leaf.get("title", "Untitled Section")
    section_description = leaf.get("description", "")
    section_order = current_index + 1
    expected_word_count = leaf.get("expected_word_count", 450)

    log(f"Write Section: writing leaf {section_order}/{total_leaves}: '{section_title}'", "STEP")

    block_indices = evidence_buckets.get(leaf_id, [])
    evidence_blocks = []
    for bi in block_indices:
        try:
            idx = int(bi)
            if 0 <= idx < len(deduped_blocks):
                evidence_blocks.append(deduped_blocks[idx])
        except (ValueError, IndexError):
            continue

    log(f"Write Section: {len(evidence_blocks)} evidence blocks for this section", "STEP")

    evidence_text_parts = []
    source_urls = set()
    for i, block in enumerate(evidence_blocks):
        verbatim = block.get("verbatim", "")
        canonical_ref = block.get("canonical_ref", "")
        source_url = block.get("source_url", "")
        source_title = block.get("source_title", "")

        if source_url:
            source_urls.add(f"{source_title} - {source_url}")

        part = f"### Evidence Block {i + 1}\n"
        if canonical_ref:
            part += f"**Reference:** {canonical_ref}\n"
        if verbatim:
            part += f"{verbatim}\n"
        if source_url:
            part += f"**Source:** {source_title} - {source_url}\n"
        evidence_text_parts.append(part)

    evidence_bucket_text = "\n\n---\n\n".join(evidence_text_parts) if evidence_text_parts else "No evidence blocks assigned."

    # Build m_global: rolling memory summary
    m_global = _build_rolling_summary(completed_sections, master_outline)
    remaining_titles = [
        n.get("title", "Untitled")
        for n in outline_leaf_nodes[current_index + 1 : current_index + 6]
    ]
    if remaining_titles:
        m_global += f"\n\nUpcoming sections: {', '.join(remaining_titles)}"

    # Build m_local: last 2 paragraphs of previous section
    m_local = ""
    if completed_sections:
        prev_file = completed_sections[-1].get("file_path", "")
        m_local = _extract_tail_paragraphs_from_file(prev_file, 2)

    # Build messages for LLM
    if expected_word_count <= 4000:
        word_count_guidance = "WORD COUNT GUIDANCE: This section has a moderate scope. Generate COMPREHENSIVELY — minimum 4000 Token, maximum 6000 Token. The evidence is abundant; cover it thoroughly."
    else:
        word_count_guidance = "WORD COUNT GUIDANCE: This section has a large scope. Generate CONCISELY but completely — minimum 3000 Token, maximum 5000 Token. Synthesize the abundant evidence without fluff."

    messages = [
        SystemMessage(content=SECTION_WRITER_ROLLING_SYSTEM_PROMPT),
        HumanMessage(
            content=SECTION_WRITER_ROLLING_USER_PROMPT.format(
                section_order=section_order,
                total_sections=total_leaves,
                section_title=section_title,
                section_description=section_description,
                expected_word_count=expected_word_count,
                word_count_guidance=word_count_guidance,
                m_global=m_global,
                m_local=m_local,
                evidence_bucket=evidence_bucket_text,
            )
        ),
    ]

    # Get LLM with retry logic
    log("Write Section: calling section writer LLM", "STEP")

    # Build input text for token counting
    input_text = (
        f"Section: {section_title}\n"
        f"Description: {section_description}\n"
        f"Expected word count: {expected_word_count}\n"
        f"m_global: {m_global}\n"
        f"m_local: {m_local}\n"
        f"evidence_bucket: {evidence_bucket_text}"
    )

    result = _llm_with_fallback(
        messages,
        model_tier="gemini",
        node_name="write_section_node",
        temperature=0.3,
        max_tokens=8192,
    )

    if result is None:
        log_error(Exception("Write Section: all retries exhausted"), "write_section_node")
        return {
            **state,
            "section_writing_complete": True,
            "research_phase": "stitching",
        }

    # Extract response text
    if hasattr(result, "content"):
        response_text = str(result.content)
    elif hasattr(result, "model_dump"):
        response_text = str(result.model_dump())
    else:
        response_text = str(result)

    # Handle LangChain content that may be a list of {type, text} objects
    if isinstance(result.content, list):
        response_text = "".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in result.content
        )

    section_word_count = len(response_text.split())
    log(f"Write Section: generated {section_word_count} words", "RESULT")

    # Free LLM response memory immediately
    del result
    del messages
    gc.collect()

    # Write section to file
    file_path = _get_section_file_path(run_id, leaf_id)
    _write_section_to_file(file_path, section_title, response_text, list(source_urls))

    # Add section to completed (only metadata + file_path, no content in memory)
    new_completed = list(completed_sections)
    new_completed.append(
        {
            "leaf_id": leaf_id,
            "title": section_title,
            "file_path": file_path,
            "word_count": section_word_count,
            "sources": list(source_urls),
        }
    )

    result_state = {
        **state,
        "outline_leaf_nodes": outline_leaf_nodes,
        "current_leaf_index": current_index + 1,
        "completed_sections": new_completed,
        "rolling_memory_summary": _build_rolling_summary(new_completed, master_outline),
        "section_writing_complete": False,
    }

    gc.collect()
    log_process_end(
        "write_section_node",
        f"leaf={section_order}/{total_leaves}, words={section_word_count}",
    )

    # --- CHECKPOINT: Save state after completion ---
    save_checkpoint(run_id, "write_section", result_state)

    return result_state