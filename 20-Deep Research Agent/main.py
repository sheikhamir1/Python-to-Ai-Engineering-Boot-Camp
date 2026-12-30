import sys
import os
import time
import argparse
import requests

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.graph import graph, initial_state
from langgraph.types import Command
from src.utils.logger import log
from src.utils.checkpoint import load_checkpoint, list_checkpoints


def _check_ollama():
    """Check if Ollama is running. Returns True if available."""
    ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    try:
        response = requests.get(f"{ollama_host}/api/tags", timeout=3)
        return response.status_code == 200
    except requests.ConnectionError:
        return False
    except Exception:
        return False


def main():
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description="Deep Research Agent — Book-Writing Pipeline")
    parser.add_argument("--resume", type=str, default=None, help="Resume from a checkpoint run ID")
    parser.add_argument("--list-checkpoints", action="store_true", help="List all available checkpoints")
    args = parser.parse_args()

    # List checkpoints mode
    if args.list_checkpoints:
        checkpoints = list_checkpoints()
        if not checkpoints:
            print("No checkpoints found.")
            return
        print("Available checkpoints:")
        for cp in checkpoints:
            state = load_checkpoint(cp)
            if state:
                print(f"  {cp} — topic: {state.get('topic', 'N/A')}, phase: {state.get('research_phase', 'N/A')}, run_id: {state.get('run_id', 'N/A')}")
        return

    start_time = time.time()
    print("=" * 60)
    print("DEEP RESEARCH AGENT — Book-Writing Pipeline")
    print("=" * 60)

    # Resume from checkpoint
    if args.resume:
        print(f"\nResuming from checkpoint: {args.resume}")
        saved_state = load_checkpoint(args.resume)
        if saved_state is None:
            print(f"Error: Checkpoint '{args.resume}' not found.")
            print("Use --list-checkpoints to see available checkpoints.")
            return
        state = saved_state
        print(f"Loaded state: topic='{state.get('topic')}', phase='{state.get('research_phase')}'")
        print(f"  Atomic blocks: {len(state.get('atomic_blocks', []))}")
        print(f"  Deduped blocks: {len(state.get('deduped_blocks', []))}")
        print(f"  Sections written: {len(state.get('completed_sections', []))}")
    else:
        # Get topic from user
        # userInputTest = "what is the future Development is going on in the AI Filed only one section is needed"
        # topic = userInputTest
        topic = input("\nEnter research topic: ").strip()
        if not topic:
            print("Error: Topic cannot be empty.")
            return

        # Check Ollama is running before proceeding
        print("Checking Ollama connection...")
        if not _check_ollama():
            print("\n" + "=" * 60)
            print("WARNING: Ollama is not running.")
            print("=" * 60)
            print("Please start Ollama and try again:")
            print("  1. Open Ollama from Start Menu")
            print("  2. Wait for the system tray icon to appear")
            print("  3. Re-run this script")
            print("=" * 60)
            return
        print("Ollama is running. Proceeding...")

        # Optional: section count
        sections_input = input("Enter number of sections (default 5): ").strip()
        sections_per_topic = int(sections_input) if sections_input.isdigit() else 5

        search_input = input("Enter search results per section (default 5): ").strip()
        search_max_results = int(search_input) if search_input.isdigit() else 5

        # Build initial state
        state = initial_state(topic)
        state["sections_per_topic"] = sections_per_topic
        state["search_max_results"] = search_max_results

    config = {"configurable": {"thread_id": "run-1"}}

    print("\n[1] Running graph — generating Table of Contents...")
    result = graph.invoke(state, config=config)

    # Handle TOC approval (human-in-the-loop)
    interrupt_data = result.get("__interrupt__")
    if interrupt_data:
        print("\n" + "=" * 60)
        print("TABLE OF CONTENTS — PENDING APPROVAL")
        print("=" * 60)

        # Display TOC
        toc = result.get("toc", [])
        for i, s in enumerate(toc, 1):
            print(f"  {i}. {s.get('title', 'Untitled')}")
            print(f"     {s.get('description', '')}")

        print("\nOptions:")
        print("  approve   — Accept TOC and proceed with research")
        print("  update    — Edit TOC (not implemented in CLI, will use as-is)")
        print("  reject    — Stop research")

        user_choice = input("\nYour choice (approve/update/reject): ").strip().lower()

        if user_choice == "reject":
            print("Research cancelled by user.")
            return

        if user_choice == "approve":
            result = graph.invoke(Command(resume="approve"), config=config)
        else:
            # Treat any other input as approve to proceed
            result = graph.invoke(Command(resume="approve"), config=config)

    # Check final result
    if result.get("research_phase") == "done":
        elapsed = time.time() - start_time
        print("\n" + "=" * 60)
        print("RESEARCH COMPLETE")
        print("=" * 60)
        print(f"Topic: {result.get('topic')}")
        print(f"Sections requested: {result.get('sections_per_topic', 5)}")
        print(f"Sections written: {len(result.get('completed_sections', []))}")
        print(f"Final report length: {len(result.get('final_report', ''))} chars")

        final_report = result.get("final_report", "")
        if final_report:
            print("\n" + "=" * 60)
            print("FINAL REPORT (first 1000 chars)")
            print("=" * 60)
            print(final_report[:1000])
            print("\n... (see output/ folder for full report)")

        # --- Print timing and token summary ---
        from src.utils.logger import get_token_tracker
        tracker = get_token_tracker()
        summary_lines = []
        summary_lines.append("=" * 60)
        summary_lines.append("RUN SUMMARY")
        summary_lines.append("=" * 60)
        summary_lines.append("Total time: " + str(round(elapsed, 1)) + " seconds (" + str(round(elapsed/60, 1)) + " minutes)")
        summary_lines.append("Topic: " + str(result.get('topic')))
        summary_lines.append("Sections requested: " + str(result.get('sections_per_topic', 5)))
        summary_lines.append("Sections written: " + str(len(result.get('completed_sections', []))))
        summary_lines.append("Final report length: " + str(len(result.get('final_report', ''))) + " chars")
        summary_lines.append("")
        summary_lines.append("TOKEN USAGE BY NODE:")
        summary_lines.append("-" * 60)
        grand_total = 0
        for node_name, stats in tracker.items():
            grand_total += stats["total"]
            summary_lines.append(f"  {node_name}: calls={stats['calls']}, input={stats['input']}, output={stats['output']}, total={stats['total']}")
        summary_lines.append("-" * 60)
        summary_lines.append(f"  TOTAL LLM TOKENS: {grand_total}")
        summary_lines.append("=" * 60)

        # Print to terminal
        for line in summary_lines:
            print(line)

        # Log to file
        for line in summary_lines:
            log(line, "SUMMARY")
    else:
        print(f"\nGraph ended at phase: {result.get('research_phase')}")


if __name__ == "__main__":
    main()
