r"""
Streamlit App — Deep Research Agent (Book-Writing Pipeline)

Run with:
    .venv\Scripts\streamlit run app.py

Features:
- Topic input with configurable section count
- Dev mode: override search max_results for testing
- Human-in-the-loop TOC approval (Approve / Reject / Update)
- Real-time progress bar with step-by-step status updates
- Final report display with download button
- Reports tab: browse and view all previously generated reports
"""
import sys
import os
import time
import glob
import requests

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
st.set_page_config(layout="wide")

from src.graph import graph, initial_state
from langgraph.types import Command
from src.utils.logger import log, get_token_tracker
from src.utils.checkpoint import list_checkpoints, load_checkpoint


# =============================================================================
# SESSION STATE INITIALIZATION
# =============================================================================
if "phase" not in st.session_state:
    st.session_state.phase = "input"
if "result" not in st.session_state:
    st.session_state.result = None
if "config" not in st.session_state:
    st.session_state.config = None
if "topic" not in st.session_state:
    st.session_state.topic = ""
if "sections_per_topic" not in st.session_state:
    st.session_state.sections_per_topic = 5
if "search_max_results" not in st.session_state:
    st.session_state.search_max_results = 10
if "start_time" not in st.session_state:
    st.session_state.start_time = None
if "progress" not in st.session_state:
    st.session_state.progress = 0.0
if "status_message" not in st.session_state:
    st.session_state.status_message = ""
if "completed_steps" not in st.session_state:
    st.session_state.completed_steps = []
if "view_report" not in st.session_state:
    st.session_state.view_report = None
if "is_resume" not in st.session_state:
    st.session_state.is_resume = False


# =============================================================================
# SIDEBAR — Configuration
# =============================================================================
with st.sidebar:
    st.header("Configuration")

    st.session_state.topic = st.text_input(
        "Research Topic",
        value=st.session_state.topic,
        placeholder="e.g., What Is MCP",
    )

    st.session_state.sections_per_topic = st.number_input(
        "Number of Sections",
        min_value=1,
        max_value=50,
        value=st.session_state.sections_per_topic,
        help="Maximum sections for the report. LLM decides actual count based on data.",
    )

    # Dev/test override for search max_results
    st.session_state.search_max_results = st.number_input(
        "Search Results per Section (dev)",
        min_value=1,
        max_value=20,
        value=st.session_state.search_max_results,
        help="Number of Tavily search results per TOC section. Default: 5. Increase for more data.",
    )

    st.divider()

    # Ollama status
    st.subheader("Ollama Status")

    
    try:
        # 1. Get raw URL from OLLAMA_HOST or OLLAMA_URL
        raw_url = os.getenv("OLLAMA_HOST") or os.getenv("OLLAMA_URL") or "http://localhost:11434"
        
        # 2. Add http:// if OLLAMA_HOST was set as just "127.0.0.1:11434" or "0.0.0.0:11434"
        if not raw_url.startswith(("http://", "https://")):
            raw_url = f"http://{raw_url}"
            
        # 3. Strip '/api/embed' or '/api' to get the clean base host (http://localhost:11434)
        ollama_host = raw_url.split("/api")[0].rstrip("/")

        # 4. Check the /api/tags endpoint
        resp = requests.get(f"{ollama_host}/api/tags", timeout=3)
        if resp.status_code == 200:
            models = [m["name"] for m in resp.json().get("models", [])]
            st.success(f"Connected — {len(models)} models")
            st.caption(f"Embedding: {os.getenv('OLLAMA_EMBEDDING_MODEL', 'qwen3-embedding:0.6b')}")
        else:
            st.error(f"Ollama not responding (Status: {resp.status_code})")
    except Exception as e:
        st.error("Ollama not running")
        st.caption(f"Start Ollama from Start Menu (Error: {e})")
        st.divider()

    # Reset button
    if st.button("Reset", type="secondary"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

    st.divider()

    # Resume from checkpoint
    st.subheader("Resume Research")
    checkpoints = list_checkpoints()
    if checkpoints:
        selected_cp = st.selectbox(
            "Select checkpoint",
            checkpoints,
            key="resume_checkpoint_select",
        )
        if st.button("Resume", type="primary", key="resume_btn"):
            try:
                saved_state = load_checkpoint(selected_cp)
                if saved_state is None:
                    st.error("Checkpoint not found.")
                else:
                    st.session_state.topic = saved_state.get("topic", "")
                    st.session_state.sections_per_topic = saved_state.get("sections_per_topic", 5)
                    st.session_state.search_max_results = saved_state.get("search_max_results", 5)
                    st.session_state.config = {"configurable": {"thread_id": f"resume-{selected_cp}"}}
                    st.session_state.result = saved_state

                    # Determine phase based on checkpoint state
                    toc_status = saved_state.get("toc_approval_status", "")
                    research_phase = saved_state.get("research_phase", "")
                    final_report = saved_state.get("final_report")

                    if final_report:
                        st.session_state.phase = "done"
                        st.session_state.start_time = time.time()
                    elif toc_status == "pending":
                        st.session_state.phase = "toc_review"
                        toc = saved_state.get("toc", [])
                        st.session_state.result = {"toc": toc, "topic": saved_state.get("topic", "")}
                    elif research_phase == "section_writing" or research_phase == "section_writing":
                        st.session_state.phase = "running_research"
                        st.session_state.start_time = time.time()
                        st.session_state.is_resume = True
                    elif research_phase == "stitching":
                        st.session_state.phase = "running_research"
                        st.session_state.start_time = time.time()
                        st.session_state.is_resume = True
                    else:
                        st.session_state.phase = "input"
                        st.info(f"Loaded checkpoint. Phase: {research_phase}")

                    st.success(f"Resumed from {selected_cp}")
                    st.rerun()
            except Exception as e:
                st.error(f"Error loading checkpoint: {e}")
    else:
        st.caption("No checkpoints available")


# =============================================================================
# MAIN AREA
# =============================================================================
st.title("Deep Research Agent")

# Tabs
reports_tab, research_tab = st.tabs(["Reports", "Research"])

# =============================================================================
# REPORTS TAB — Browse and view previously generated reports
# =============================================================================
with reports_tab:
    st.subheader("Generated Reports")

    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
    report_files = sorted(
        [f for f in os.listdir(output_dir) if f.endswith(".md")]
        if os.path.exists(output_dir) else [],
        reverse=True,
    )

    if not report_files:
        st.info("No reports generated yet. Run a research query to generate one.")
    else:
        st.write(f"Found {len(report_files)} report(s) in output/")

        selected_report = st.selectbox(
            "Select a report to view",
            report_files,
            index=0,
        )

        if selected_report:
            report_path = os.path.join(output_dir, selected_report)
            report_content = open(report_path, "r", encoding="utf-8").read()

            col1, col2 = st.columns([5, 1])
            with col1:
                st.markdown(report_content, unsafe_allow_html=True)
            with col2:
                st.download_button(
                    label="Download (.md)",
                    data=report_content,
                    file_name=selected_report,
                    mime="text/markdown",
                )
                size_chars = len(report_content)
                st.caption(f"Size: {size_chars:,} chars")
                st.caption(f"File: {selected_report}")

# =============================================================================
# RESEARCH TAB — Research pipeline
# =============================================================================
with research_tab:
    # Phase: Input
    if st.session_state.phase == "input":
        st.info("Enter a research topic in the sidebar and click Start Research.")

        if st.button("Start Research", type="primary", disabled=not st.session_state.topic):
            # Check Ollama
            try:
                import requests
                raw_url = os.getenv("OLLAMA_HOST") or os.getenv("OLLAMA_URL") or "http://localhost:11434"
                if not raw_url.startswith(("http://", "https://")):
                    raw_url = f"http://{raw_url}"
                ollama_host = raw_url.split("/api")[0].rstrip("/")
                resp = requests.get(f"{ollama_host}/api/tags", timeout=3)
                if resp.status_code != 200:
                    st.error("Ollama is not running. Please start Ollama and try again.")
                    st.stop()
            except Exception:
                st.error("Ollama is not running. Please start Ollama and try again.")
                st.stop()

            st.session_state.start_time = time.time()
            st.session_state.phase = "running_toc"
            st.session_state.progress = 0.0
            st.session_state.status_message = ""
            st.session_state.completed_steps = []
            st.session_state.is_resume = False
            st.rerun()

    # Phase: Running TOC Generation (with streaming)
    elif st.session_state.phase == "running_toc":
        st.subheader("Step 1: Generating Table of Contents")

        progress_bar = st.progress(0.0)
        status_text = st.empty()

        status_text.text("Initializing...")

        state = initial_state(st.session_state.topic)
        state["sections_per_topic"] = st.session_state.sections_per_topic
        state["search_max_results"] = st.session_state.search_max_results

        config = {"configurable": {"thread_id": "streamlit-run-1"}}

        try:
            for chunk in graph.stream(state, config=config):
                if "__interrupt__" in chunk:
                    # Extract toc from interrupt data
                    interrupt_data = chunk["__interrupt__"]
                    if isinstance(interrupt_data, tuple):
                        interrupt_data = interrupt_data[0]
                    if hasattr(interrupt_data, "value"):
                        interrupt_data = interrupt_data.value
                    toc = interrupt_data.get("toc", []) if isinstance(interrupt_data, dict) else []

                    status_text.text("TOC ready for review")
                    progress_bar.progress(1.0)

                    # Store toc in result format for toc_review phase
                    st.session_state.result = {"toc": toc, "topic": st.session_state.topic}
                    st.session_state.config = config
                    st.session_state.phase = "toc_review"
                    st.rerun()
                    break

                for node_name, node_output in chunk.items():
                    if node_name == "toc_generator":
                        status_text.text("TOC generated successfully!")
                        progress_bar.progress(0.5)
                        st.session_state.completed_steps.append("TOC Generation")

        except Exception as e:
            st.error(f"Error during TOC generation: {e}")
            st.session_state.phase = "input"

    # Phase: TOC Review (Human-in-the-Loop)
    elif st.session_state.phase == "toc_review":
        result = st.session_state.result
        toc = result.get("toc", []) if isinstance(result, dict) else []

        st.subheader("Table of Contents — Pending Approval")
        st.write(f"**Topic:** {st.session_state.topic}")

        for i, s in enumerate(toc, 1):
            st.write(f"**{i}. {s.get('title', 'Untitled')}**")
            st.caption(s.get("description", ""))

        st.divider()

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("Approve", type="primary"):
                st.session_state.phase = "running_research"
                st.rerun()

        with col2:
            if st.button("Reject"):
                st.session_state.phase = "rejected"
                st.rerun()

        with col3:
            feedback = st.text_input("Feedback for update", key="toc_feedback")
            if st.button("Update"):
                st.session_state.feedback = feedback
                st.session_state.phase = "running_update"
                st.rerun()

    # Phase: Running Update (TOC revision)
    elif st.session_state.phase == "running_update":
        with st.spinner("Revising Table of Contents..."):
            config = st.session_state.config
            feedback = st.session_state.get("feedback", "")
            result = graph.invoke(
                {"toc_approval_status": "needs_update", "toc_user_feedback": feedback},
                config=config,
            )
            # Extract toc from result
            if isinstance(result, dict):
                toc = result.get("toc", [])
            else:
                toc = []
            st.session_state.result = {"toc": toc, "topic": st.session_state.topic}
            st.session_state.phase = "toc_review"
            st.rerun()

    # Phase: Running Research Pipeline (with streaming progress)
    elif st.session_state.phase == "running_research":
        st.subheader("Step 2: Running Research Pipeline")

        progress_bar = st.progress(0.0)
        status_text = st.empty()
        steps_container = st.container()

        completed = []
        step_weights = {
            "section_writer": 0.15,
            "dedup_merge": 0.25,
            "generate_outline": 0.35,
            "map_evidence": 0.45,
            "write_section": 0.85,
            "stitch_report": 1.0,
        }

        config = st.session_state.config

        try:
            if st.session_state.is_resume:
                # Resume: invoke with loaded state (TOC already approved)
                _stream_input = st.session_state.result
            else:
                _stream_input = Command(resume="approve")

            for chunk in graph.stream(_stream_input, config=config):
                if "__interrupt__" in chunk:
                    continue

                for node_name, node_output in chunk.items():
                    if node_name in step_weights:
                        progress = step_weights[node_name]
                        progress_bar.progress(progress)

                        messages = {
                            "section_writer": "Extracting atomic blocks from search results...",
                            "dedup_merge": "Deduplicating and merging atomic blocks...",
                            "generate_outline": "Generating master hierarchical outline...",
                            "map_evidence": "Mapping evidence to outline sections...",
                            "write_section": "Writing section content with rolling memory...",
                            "stitch_report": "Assembling final report...",
                        }
                        status_text.text(messages.get(node_name, f"Processing {node_name}..."))

                        step_labels = {
                            "section_writer": "Atomic Extraction",
                            "dedup_merge": "Dedup Merge",
                            "generate_outline": "Outline Generation",
                            "map_evidence": "Evidence Mapping",
                            "write_section": "Section Writing",
                            "stitch_report": "Report Stitching",
                        }
                        label = step_labels.get(node_name, node_name)
                        if label not in completed:
                            completed.append(label)
                            with steps_container:
                                st.write(f"✅ {label}")

                        # Update result with latest node output
                        if isinstance(node_output, dict):
                            if "final_report" in node_output:
                                st.session_state.result = node_output
                            elif "completed_sections" in node_output:
                                # Merge into existing result
                                if st.session_state.result is None:
                                    st.session_state.result = node_output
                                else:
                                    st.session_state.result.update(node_output)

            # Mark complete
            progress_bar.progress(1.0)
            status_text.text("Research complete!")

            # Get final result from graph state if needed
            if st.session_state.result is None or "final_report" not in (st.session_state.result or {}):
                state = graph.get_state(config)
                if state and state.values:
                    st.session_state.result = state.values

            st.session_state.phase = "done"
            st.rerun()

        except Exception as e:
            st.error(f"Error during research: {e}")
            st.session_state.phase = "input"

    # Phase: Rejected
    elif st.session_state.phase == "rejected":
        st.error("Research cancelled by user.")
        if st.button("Start Over"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

    # Phase: Done
    elif st.session_state.phase == "done":
        result = st.session_state.result or {}
        elapsed = time.time() - st.session_state.start_time if st.session_state.start_time else 0

        st.success("Research Complete!")

        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Sections Written", len(result.get("completed_sections", [])))
        col2.metric("Report Length", f"{len(result.get('final_report', ''))} chars")
        col3.metric("Time", f"{elapsed/60:.1f} min")
        col4.metric("Deduped Blocks", len(result.get("deduped_blocks", [])))

        # Token summary
        tracker = get_token_tracker()
        if tracker:
            with st.expander("Token Usage Summary"):
                for node_name, stats in tracker.items():
                    st.write(f"**{node_name}**: calls={stats['calls']}, input={stats['input']}, output={stats['output']}, total={stats['total']}")
                grand_total = sum(s["total"] for s in tracker.values())
                st.write(f"**TOTAL LLM TOKENS: {grand_total}**")

        # Summary section (shown in UI only, not in report)
        st.divider()
        st.subheader("Research Summary")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Sections Written", len(result.get("completed_sections", [])))
        col2.metric("Total Words", f"{sum(s.get('word_count', 0) for s in result.get('completed_sections', [])):,}")
        col3.metric("Unique Sources", len(set(src for s in result.get("completed_sections", []) for src in s.get("sources", []))))
        col4.metric("Deduped Blocks", len(result.get("deduped_blocks", [])))

        tracker = get_token_tracker()
        if tracker:
            with st.expander("Token Usage Summary", expanded=True):
                for node_name, stats in tracker.items():
                    st.write(f"**{node_name}**: calls={stats['calls']}, input={stats['input']:,}, output={stats['output']:,}, total={stats['total']:,}")
                grand_total = sum(s["total"] for s in tracker.values())
                st.write(f"**TOTAL LLM TOKENS: {grand_total:,}**")

        # Final report
        st.divider()
        st.subheader("Final Report")
        final_report = result.get("final_report", "")
        if final_report:
            st.markdown(final_report)

            # Download button
            st.download_button(
                label="Download Report (.md)",
                data=final_report,
                file_name=f"{st.session_state.topic.replace(' ', '_')}_{time.strftime('%Y-%m-%d_%H-%M-%S')}.md",
                mime="text/markdown",
            )

        # Start over
        if st.button("Start New Research"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()