"""
TOC Generator node - decomposes topic into Table of Contents (source of truth).
"""
from langchain_core.messages import HumanMessage, SystemMessage
from src.state.schemas import ResearchState
from src.graph.schemas import TOCOutput
from src.prompts.research_prompts import TOC_GENERATOR_SYSTEM_PROMPT, TOC_GENERATOR_USER_PROMPT
from src.agents.factory import get_llm, model_factory
from src.utils.logger import (
    log,
    log_process_start,
    log_process_end,
    log_state_change,
    log_api_call,
)
from src.graph.nodes.utils import _llm_with_fallback
from src.utils.checkpoint import save_checkpoint


def toc_generator_node(state: ResearchState) -> ResearchState:
    """Generate the Table of Contents (source of truth) for the research topic."""
    # --- CHECKPOINT: Skip if already completed ---
    run_id = state.get("run_id", "unknown")
    
    if state.get("toc") and state.get("toc_approval_status") in ("pending", "approved") and not state.get("toc_user_feedback"):
        log(f"TOC Generator: SKIPPED (already completed, {len(state['toc'])} sections)", "STEP")
        return state

    log_process_start("toc_generator_node", f"topic='{state['topic']}'")

    topic = state["topic"]
    toc_user_feedback = state.get("toc_user_feedback", None)

    log(f"TOC Generator: topic='{topic}'", "STEP")
    if toc_user_feedback:
        log(f"TOC Generator: user feedback='{toc_user_feedback}'", "STEP")

    # Build user prompt with optional feedback
    user_prompt = TOC_GENERATOR_USER_PROMPT.format(topic=topic)
    if toc_user_feedback:
        user_prompt += f"\n\nUser feedback for revision: {toc_user_feedback}\nPlease revise the TOC based on this feedback."

    messages = [
        SystemMessage(content=TOC_GENERATOR_SYSTEM_PROMPT),
        HumanMessage(content=user_prompt),
    ]

    log_api_call("Gemini", "structured_output", f"schema=TOCOutput, node=toc_generator_node")
    result = _llm_with_fallback(
        messages,
        structured_output=TOCOutput,
        model_tier="gemini",
        node_name="toc_generator_node",
    )

    toc_sections = result.sections
    log(f"TOC Generator: generated {len(toc_sections)} sections", "RESULT")
    for i, s in enumerate(toc_sections, 1):
        log(f"  Section {i}: {s.title} - {s.description}...", "RESULT")

    # Convert to list of dicts for state
    toc_list = [
        {"title": s.title, "description": s.description, "order": s.order}
        for s in toc_sections
    ]

    new_state = {
        **state,
        "toc": toc_list,
        "toc_approval_status": "pending",
        "toc_user_feedback": None,
        "current_section_index": 0,
        "section_contents": [],
        "section_summaries": [],
        "research_phase": "toc_planning",
        "model_in_use": model_factory.get_current_model(),
    }
    log_state_change("toc_approval_status", None, "pending")
    log_state_change("research_phase", state.get("research_phase"), "toc_planning")

    # --- CHECKPOINT: Save state after completion ---
    save_checkpoint(run_id, "toc_generator", new_state)

    log_process_end("toc_generator_node", f"sections={len(toc_sections)}")
    return new_state
