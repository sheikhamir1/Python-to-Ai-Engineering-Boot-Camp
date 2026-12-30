"""
TOC Approval node - human-in-the-loop gate for table of contents.
"""
from typing import Dict, Any
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.types import interrupt
from src.state.schemas import ResearchState
from src.utils.logger import (
    log,
    log_process_start,
    log_process_end,
    log_state_change,
    log_section,
)
from src.utils.checkpoint import save_checkpoint


def toc_approval_node(state: ResearchState):
    """Human-in-the-loop gate: user approves, updates, or rejects the TOC."""
    # --- CHECKPOINT: Skip if already approved ---
    run_id = state.get("run_id", "unknown")
    if state.get("toc_approval_status") == "approved":
        log(f"TOC Approval: SKIPPED (already approved)", "STEP")
        return state

    log_process_start(
        "toc_approval_node",
        f"toc_approval_status={state.get('toc_approval_status', 'pending')}",
    )

    toc = state.get("toc", [])
    topic = state["topic"]
    toc_user_feedback = state.get("toc_user_feedback", None)

    log(f"TOC Approval: {len(toc)} sections pending user decision", "STEP")

    # Build TOC display for user
    toc_display = "\n".join(
        f"{i+1}. {s['title']} — {s['description']}"
        for i, s in enumerate(toc)
    ) if toc else "No sections generated."

    log_section("TABLE OF CONTENTS — PENDING APPROVAL")
    log(f"Topic: {topic}", "INFO")
    log(f"TOC:\n{toc_display}", "INFO")
    log_section("END OF TOC")

    # Use LangGraph interrupt to pause and wait for user input
    user_response = interrupt({
        "toc": toc,
        "topic": topic,
        "toc_user_feedback": toc_user_feedback,
        "message": "Please review the Table of Contents. Choose: 'approve', 'update <feedback>', or 'reject'.",
    })

    log(f"TOC Approval: user response received", "STEP")

    # Parse user response
    response_lower = user_response.lower().strip() if isinstance(user_response, str) else ""

    if response_lower == "approve":
        log(f"TOC Approval: user approved TOC", "RESULT")
        new_state = {
            **state,
            "toc_approval_status": "approved",
            "research_phase": "section_writing",
        }
        save_checkpoint(run_id, "toc_approval", new_state)
        log_process_end("toc_approval_node", "approved")
        return new_state
    elif response_lower == "reject":
        log(f"TOC Approval: user rejected TOC — stopping research", "RESULT")
        new_state = {
            **state,
            "toc_approval_status": "rejected",
            "research_phase": "done",
        }
        save_checkpoint(run_id, "toc_approval", new_state)
        log_process_end("toc_approval_node", "rejected")
        return new_state
    elif response_lower.startswith("update"):
        # Extract feedback after "update"
        feedback = response_lower[len("update"):].strip()
        if not feedback:
            feedback = "Please revise the TOC based on user feedback."
        log(f"TOC Approval: user requested update — feedback='{feedback}'", "RESULT")
        new_state = {
            **state,
            "toc_approval_status": "needs_update",
            "toc_user_feedback": feedback,
            "research_phase": "toc_planning",
        }
        save_checkpoint(run_id, "toc_approval", new_state)
        log_process_end("toc_approval_node", "needs_update")
        return new_state
    else:
        # Unrecognized response — treat as update with the raw text as feedback
        log(
            f"TOC Approval: unrecognized response '{user_response}', treating as update feedback",
            "WARN",
        )
        new_state = {
            **state,
            "toc_approval_status": "needs_update",
            "toc_user_feedback": str(user_response),
            "research_phase": "toc_planning",
        }
        save_checkpoint(run_id, "toc_approval", new_state)
        log_process_end("toc_approval_node", "needs_update")
        return new_state
