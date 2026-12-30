"""
Checkpoint utility for Deep Research Agent.

Saves and loads graph state after each node completes, so the user can
resume a failed/interrupted run from any step using a unique run ID.

Usage:
    from src.utils.checkpoint import save_checkpoint, load_checkpoint, list_checkpoints

    # Save after a node completes:
    save_checkpoint(run_id, node_name, state)

    # Load to resume:
    state = load_checkpoint(run_id)

    # List all checkpoints:
    list_checkpoints()
"""
import json
import os
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

CHECKPOINT_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "checkpoints",
)


def generate_run_id() -> str:
    """Generate a unique run ID based on timestamp + short UUID."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    short_uuid = uuid.uuid4().hex[:6]
    return f"run_{timestamp}_{short_uuid}"


def _get_run_dir(run_id: str) -> str:
    """Get the directory path for a specific run."""
    return os.path.join(CHECKPOINT_DIR, run_id)


def save_checkpoint(run_id: str, node_name: str, state: Dict[str, Any]) -> str:
    """Save the current state after a node completes.

    Creates:
        checkpoints/{run_id}/state.json  — full state snapshot (lightweight, excludes bulk data)
        checkpoints/{run_id}/README.md    — instructions for resuming

    Returns the path to the saved state file.
    """
    run_dir = _get_run_dir(run_id)
    os.makedirs(run_dir, exist_ok=True)

    # Create lightweight checkpoint state (exclude bulk data that's stored on disk)
    checkpoint_state = _create_checkpoint_state(state)

    # Save state as JSON
    state_path = os.path.join(run_dir, "state.json")
    serializable_state = _make_serializable(checkpoint_state)
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(serializable_state, f, indent=2, ensure_ascii=False, default=str)

    # Save README.md with instructions
    _save_readme(run_dir, run_id, node_name, state)

    return state_path


def _create_checkpoint_state(state: Dict[str, Any]) -> Dict[str, Any]:
    """Create a lightweight checkpoint state by excluding bulky fields that are stored on disk."""
    # Fields to exclude from checkpoint (they're stored on disk or can be rebuilt)
    EXCLUDE_FROM_CHECKPOINT = {
        "atomic_blocks",       # Cleared after dedup, not needed
        "section_contents",    # Not used in new architecture
        "section_summaries",   # Not used in new architecture
        "completed_sections",  # Only metadata kept; full content on disk
        "final_report",        # Written to output file, not needed in checkpoint
    }

    checkpoint_state = {}
    for k, v in state.items():
        if k not in EXCLUDE_FROM_CHECKPOINT:
            checkpoint_state[k] = v

    # For completed_sections, keep only metadata (no content)
    if "completed_sections" in state:
        checkpoint_state["completed_sections"] = [
            {
                "leaf_id": s.get("leaf_id"),
                "title": s.get("title"),
                "file_path": s.get("file_path"),
                "word_count": s.get("word_count"),
                "sources": s.get("sources"),
            }
            for s in state["completed_sections"]
        ]

    return checkpoint_state


def _make_serializable(obj: Any) -> Any:
    """Convert non-JSON-serializable objects to strings."""
    if isinstance(obj, dict):
        return {k: _make_serializable(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [_make_serializable(item) for item in obj]
    elif isinstance(obj, (str, int, float, bool, type(None))):
        return obj
    else:
        return str(obj)


def _save_readme(run_dir: str, run_id: str, last_completed_node: str, state: Dict[str, Any]) -> None:
    """Save a README.md file with instructions for resuming."""
    readme_path = os.path.join(run_dir, "README.md")

    topic = state.get("topic", "Unknown")
    phase = state.get("research_phase", "unknown")
    completed_sections = len(state.get("completed_sections", []))
    total_sections = len(state.get("outline_leaf_nodes", []))
    atomic_blocks = len(state.get("atomic_blocks", []))
    deduped_blocks = len(state.get("deduped_blocks", []))

    # Compute step status values
    s1 = "done" if state.get("toc") else "pending"
    s2 = "done" if state.get("toc_approval_status") == "approved" else "pending"
    s3 = "done" if state.get("atomic_blocks") else "pending"
    s4 = "done" if state.get("deduped_blocks") else "pending"
    s5 = "done" if state.get("master_outline") else "pending"
    s6 = "done" if state.get("evidence_buckets") else "pending"
    s7 = "done" if state.get("completed_sections") else "pending"
    s8 = "done" if state.get("final_report") else "pending"

    content = f"""# Checkpoint: {run_id}

## Run Details

| Field | Value |
|-------|-------|
| **Run ID** | `{run_id}` |
| **Topic** | {topic} |
| **Last Completed Node** | `{last_completed_node}` |
| **Research Phase** | `{phase}` |
| **Atomic Blocks** | {atomic_blocks} |
| **Deduped Blocks** | {deduped_blocks} |
| **Sections Written** | {completed_sections} / {total_sections} |
| **Saved At** | {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} |

## How to Resume

If this run was interrupted, you can resume from where it left off:

```powershell
cd "D:\\Coding\\Gen AI\\project\\Deep Research agent"
.venv\\Scripts\\Activate.ps1
.venv\\Scripts\\python main.py --resume {run_id}
```

The graph will automatically skip already-completed steps and continue from `{last_completed_node}`.

## Step Progress

| Step | Node | Status |
|------|------|--------|
| 1 | toc_generator | {s1} |
| 2 | toc_approval | {s2} |
| 3 | section_writer | {s3} |
| 4 | dedup_merge | {s4} |
| 5 | generate_outline | {s5} |
| 6 | map_evidence | {s6} |
| 7 | write_section | {s7} ({completed_sections}/{total_sections}) |
| 8 | stitch_report | {s8} |

## Files in This Folder

- `state.json` - Full state snapshot (JSON)
- `README.md` - This file
"""
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(content)


def load_checkpoint(run_id: str) -> Optional[Dict[str, Any]]:
    """Load a saved state from checkpoint.

    Returns the state dict if found, None otherwise.
    """
    state_path = os.path.join(_get_run_dir(run_id), "state.json")
    if not os.path.exists(state_path):
        print(f"Checkpoint not found: {run_id}")
        return None
    with open(state_path, "r", encoding="utf-8") as f:
        return json.load(f)


def list_checkpoints() -> List[str]:
    """List all available checkpoint run IDs."""
    if not os.path.exists(CHECKPOINT_DIR):
        return []
    return sorted(
        [d for d in os.listdir(CHECKPOINT_DIR) if os.path.isdir(os.path.join(CHECKPOINT_DIR, d))],
        reverse=True,
    )


def get_latest_checkpoint() -> Optional[str]:
    """Get the most recent checkpoint run ID."""
    checkpoints = list_checkpoints()
    return checkpoints[0] if checkpoints else None
