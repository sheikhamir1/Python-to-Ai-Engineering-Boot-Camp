"""
Generate Outline Node - Phase 3: Master Hierarchical Outline.

Takes deduped atomic blocks, sends their subtopic labels to a Planner LLM,
which generates a deep hierarchical outline (40-60 leaf nodes).
"""
import json
from typing import List, Dict
from langchain_core.messages import HumanMessage, SystemMessage
from src.state.schemas import ResearchState
from src.prompts.research_prompts import (
    OUTLINE_PLANNER_SYSTEM_PROMPT,
    OUTLINE_PLANNER_USER_PROMPT,
)
from src.graph.nodes.utils import _llm_with_fallback
from src.utils.logger import (
    log,
    log_process_start,
    log_process_end,
    log_error,
)
from src.utils.checkpoint import save_checkpoint


def generate_outline_node(state: ResearchState) -> dict:
    """Phase 3: Generate Master Hierarchical Outline from deduped blocks.

    Sends subtopic labels (not full verbatim text) to Planner LLM.
    The LLM designs a deep outline with 40-60 leaf nodes.
    """
    log_process_start(
        "generate_outline_node", f"deduped_blocks={len(state.get('deduped_blocks', []))}"
    )

    # --- CHECKPOINT: Skip if already completed ---
    run_id = state.get("run_id", "unknown")
    if state.get("master_outline"):
        log(f"Generate Outline: SKIPPED (already completed, {len(state['master_outline'])} nodes)", "STEP")
        return state

    deduped_blocks = state.get("deduped_blocks", [])
    topic = state["topic"]

    if not deduped_blocks:
        log("Generate Outline: no deduped blocks to plan from", "STEP")
        log_process_end("generate_outline_node", "no_blocks")
        return {
            **state,
            "master_outline": [],
            "evidence_buckets": {},
            "outline_generation_complete": False,
        }

    log(f"Generate Outline: planning from {len(deduped_blocks)} deduped blocks", "STEP")

    sections_per_topic = state.get("sections_per_topic", 50)
    log(f"Generate Outline: target sections = {sections_per_topic}", "STEP")

    # Build block summaries (subtopic labels only, not full verbatim)
    block_summaries = []
    for i, block in enumerate(deduped_blocks):
        subtopic = block.get("subtopic_label", "Untitled")
        claim = block.get("claim", "")
        canonical_ref = block.get("canonical_ref", "")
        block_summaries.append(
            f"  Block {i}: [{subtopic}] — {claim} (ref: {canonical_ref})"
        )
    block_summaries_text = "\n".join(block_summaries)

    # Build messages for the LLM
    total_words = sections_per_topic * 450
    # Use .replace() instead of .format() to avoid JSON example braces causing KeyError
    system_prompt = OUTLINE_PLANNER_SYSTEM_PROMPT.replace("{sections_per_topic}", str(sections_per_topic))
    system_prompt = system_prompt.replace("{total_words}", str(total_words))
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(
            content=OUTLINE_PLANNER_USER_PROMPT.format(
                topic=topic,
                block_summaries=block_summaries_text,
                total_blocks=len(deduped_blocks),
                sections_per_topic=sections_per_topic,
            )
        ),
    ]

    log("Generate Outline: calling planner LLM", "STEP")

    # Call planner LLM with retry logic
    result = _llm_with_fallback(
        messages,
        model_tier="gemini",
        node_name="generate_outline_node",
        temperature=0.3,
    )

    if result is None:
        log_error(Exception("Generate Outline: all retries exhausted"), "generate_outline_node")
        outline = []
    else:
        # Extract response text (handle both .content and structured output)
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

        log(f"Generate Outline: planner response:\n{response_text[:500]}", "RESULT")

        # Parse JSON outline
        try:
            start = response_text.find("[")
            end = response_text.rfind("]") + 1
            if start >= 0 and end > start:
                outline = json.loads(response_text[start:end])
            else:
                outline = json.loads(response_text)
        except (json.JSONDecodeError, ValueError) as e:
            log_error(e, "Failed to parse outline JSON from planner")
            # Try to clean and re-parse
            cleaned = response_text.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            try:
                outline = json.loads(cleaned)
            except Exception:
                outline = []

    log(f"Generate Outline: {len(outline)} outline nodes created", "RESULT")

    # Log outline structure
    for node in outline[:20]:
        indent = "  " * node.get("level", 1)
        leaf = " [LEAF]" if node.get("is_leaf") else ""
        log(f"  {indent}{node.get('order', '')}. {node.get('title', '')}{leaf}", "RESULT")

    # Check if LLM created significantly fewer sections than user requested
    sections_per_topic = state.get("sections_per_topic", 50)
    actual_leaf_nodes = [n for n in outline if n.get("is_leaf")]
    actual_leaf_count = len(actual_leaf_nodes)

    if actual_leaf_count < sections_per_topic * 0.5 and sections_per_topic > 1:
        log(
            f"WARNING: User requested {sections_per_topic} sections but LLM created only {actual_leaf_count} "
            f"sections based on available data ({actual_leaf_count/sections_per_topic*100:.0f}% of request)",
            "WARN",
        )
    elif actual_leaf_count < sections_per_topic:
        log(
            f"INFO: User requested {sections_per_topic} sections, LLM created {actual_leaf_count} sections",
            "INFO",
        )

    result_state = {
        **state,
        "master_outline": outline,
        "evidence_buckets": {},
        "outline_generation_complete": True,
    }

    log_process_end("generate_outline_node", f"outline_nodes={len(outline)}")

    # --- CHECKPOINT: Save state after completion ---
    save_checkpoint(run_id, "generate_outline", result_state)

    return result_state
