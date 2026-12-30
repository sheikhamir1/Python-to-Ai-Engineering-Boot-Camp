"""
Map Evidence Node - Phase 3: Evidence Bucket Mapping.

Assigns each deduped atomic block to exactly one leaf node in the master outline.
Creates evidence_buckets: {leaf_node_id: [block_index, ...]}.
"""
import json
from typing import List, Dict, Any
from langchain_core.messages import HumanMessage, SystemMessage
from src.state.schemas import ResearchState
from src.prompts.research_prompts import (
    EVIDENCE_MAPPING_SYSTEM_PROMPT,
    EVIDENCE_MAPPING_USER_PROMPT,
)
from src.graph.nodes.utils import _llm_with_fallback
from src.utils.logger import (
    log,
    log_process_start,
    log_process_end,
    log_error,
)
from src.utils.checkpoint import save_checkpoint


def map_evidence_node(state: ResearchState) -> dict:
    """Phase 3: Map deduped blocks to outline leaf nodes.

    Sends blocks + outline to LLM for assignment.
    Returns evidence_buckets: {leaf_node_id: [block_index, ...]}.
    """
    log_process_start(
        "map_evidence_node",
        f"blocks={len(state.get('deduped_blocks', []))}, outline_nodes={len(state.get('master_outline', []))}",
    )

    # --- CHECKPOINT: Skip if already completed ---
    run_id = state.get("run_id", "unknown")
    if state.get("evidence_buckets"):
        log(f"Map Evidence: SKIPPED (already completed, {len(state['evidence_buckets'])} buckets)", "STEP")
        return state

    deduped_blocks = state.get("deduped_blocks", [])
    master_outline = state.get("master_outline", [])
    topic = state["topic"]

    if not deduped_blocks or not master_outline:
        log("Map Evidence: missing blocks or outline", "STEP")
        log_process_end("map_evidence_node", "missing_data")
        return {
            **state,
            "evidence_buckets": {},
        }

    # Get leaf nodes only
    leaf_nodes = [n for n in master_outline if n.get("is_leaf")]
    log(f"Map Evidence: {len(leaf_nodes)} leaf nodes in outline", "STEP")

    if not leaf_nodes:
        log("Map Evidence: no leaf nodes found", "STEP")
        log_process_end("map_evidence_node", "no_leaf_nodes")
        return {
            **state,
            "evidence_buckets": {},
        }

    # Build blocks JSON for LLM (with verbatim for accurate matching)
    blocks_for_llm = []
    for i, block in enumerate(deduped_blocks):
        blocks_for_llm.append(
            {
                "block_index": i,
                "claim": block.get("claim", ""),
                "subtopic_label": block.get("subtopic_label", ""),
                "verbatim": block.get("verbatim", ""),
                "canonical_ref": block.get("canonical_ref", ""),
            }
        )

    outline_for_llm = [
        {
            "id": n.get("id", ""),
            "title": n.get("title", ""),
            "description": n.get("description", ""),
            "level": n.get("level", 1),
        }
        for n in master_outline
    ]

    messages = [
        SystemMessage(content=EVIDENCE_MAPPING_SYSTEM_PROMPT),
        HumanMessage(
            content=EVIDENCE_MAPPING_USER_PROMPT.format(
                outline_json=json.dumps(outline_for_llm, indent=2),
                blocks_json=json.dumps(blocks_for_llm, indent=2),
            )
        ),
    ]

    log("Map Evidence: calling mapping LLM", "STEP")

    # Call mapping LLM with retry logic
    result = _llm_with_fallback(
        messages,
        model_tier="gemini",
        node_name="map_evidence_node",
        temperature=0.3,
    )

    if result is None:
        log_error(Exception("Map Evidence: all retries exhausted"), "map_evidence_node")
        mapping = []
    else:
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

        log(f"Map Evidence: response tokens: {len(response_text.split())}", "RESULT")

        # Parse JSON mapping
        try:
            start = response_text.find("[")
            end = response_text.rfind("]") + 1
            if start >= 0 and end > start:
                mapping = json.loads(response_text[start:end])
            else:
                mapping = json.loads(response_text)
        except (json.JSONDecodeError, ValueError) as e:
            log_error(e, "Failed to parse evidence mapping JSON")
            # Try to clean and re-parse
            cleaned = response_text.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            try:
                mapping = json.loads(cleaned)
            except Exception:
                mapping = []

    # Build evidence_buckets: {leaf_node_id: [block_index, ...]}
    evidence_buckets: Dict[str, List[str]] = {}
    for item in mapping:
        block_idx = item.get("block_index")
        leaf_id = item.get("leaf_node_id")
        if block_idx is not None and leaf_id:
            if leaf_id not in evidence_buckets:
                evidence_buckets[leaf_id] = []
            evidence_buckets[leaf_id].append(str(block_idx))

    # Ensure every leaf node has at least one block (fallback: assign unassigned blocks)
    leaf_ids = [n.get("id", "") for n in leaf_nodes]
    assigned_blocks = set()
    for block_indices in evidence_buckets.values():
        for bi in block_indices:
            assigned_blocks.add(int(bi))

    unassigned = [i for i in range(len(deduped_blocks)) if i not in assigned_blocks]
    if unassigned:
        # Distribute unassigned blocks round-robin to leaf nodes
        for i, bi in enumerate(unassigned):
            leaf_id = leaf_ids[i % len(leaf_ids)]
            if leaf_id not in evidence_buckets:
                evidence_buckets[leaf_id] = []
            evidence_buckets[leaf_id].append(str(bi))
        log(f"Map Evidence: assigned {len(unassigned)} unassigned blocks to leaf nodes", "STEP")

    # Log bucket distribution
    for leaf_id, block_indices in evidence_buckets.items():
        leaf_node = next((n for n in master_outline if n.get("id") == leaf_id), None)
        title = leaf_node.get("title", "Unknown") if leaf_node else "Unknown"
        log(f"  {title}: {len(block_indices)} blocks", "RESULT")

    log_process_end(
        "map_evidence_node", f"buckets={len(evidence_buckets)}, total_mapped={sum(len(v) for v in evidence_buckets.values())}"
    )

    new_state = {
        **state,
        "evidence_buckets": evidence_buckets,
    }

    # --- CHECKPOINT: Save state after completion ---
    save_checkpoint(run_id, "map_evidence", new_state)

    return new_state
