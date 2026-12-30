"""
Section Writer node - Phase 1: Atomic Claim Extraction.

Processes each Tavily search result individually through Gemma model,
shredding each page into atomic knowledge blocks (JSON) instead of summarizing.
"""
import json
from typing import List, Dict, Any, Tuple
from langgraph.types import Command, Send
from langchain_google_genai.chat_models import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from concurrent.futures import ThreadPoolExecutor, as_completed
from src.state.schemas import ResearchState
from src.graph.schemas import TOCOutput, TOCSection
from src.prompts.research_prompts import (
    ATOMIC_EXTRACTION_SYSTEM_PROMPT,
    ATOMIC_EXTRACTION_USER_PROMPT,
)
from src.agents.factory import get_llm, model_factory
from src.utils.logger import (
    log,
    log_process_start,
    log_process_end,
    log_state_change,
    log_api_call,
    log_error,
    estimate_tokens,
)
from src.graph.nodes.utils import safe_print, SYSTEM_PROMPT, _retry_llm_call
from src.utils.checkpoint import save_checkpoint
from src.tools.search import TavilySearchTool
import os
import time


def extract_atomic_blocks(
    finding_text: str, finding_num: int, llm: ChatGoogleGenerativeAI
) -> Tuple[int, List[dict]]:
    """Send a single finding to the LLM and return (finding_num, list_of_atomic_blocks).

    Tries primary Gemma -> secondary Gemma -> Gemini, with 5 retries each.
    Never skips a finding — always tries all 3 models before returning empty.
    """
    try:
        log(f"  Finding {finding_num} INPUT (raw data):\n{len(finding_text)}", "RESULT")
        messages = [
            SystemMessage(content=ATOMIC_EXTRACTION_SYSTEM_PROMPT),
            HumanMessage(content=ATOMIC_EXTRACTION_USER_PROMPT.format(
                query=finding_text.split("Query: ")[1].split("\n")[0] if "Query: " in finding_text else "",
                title=finding_text.split("Title: ")[1].split("\n")[0] if "Title: " in finding_text else "",
                url=finding_text.split("URL: ")[1].split("\n")[0] if "URL: " in finding_text else "",
                content=finding_text.split("Content: ")[1] if "Content: " in finding_text else finding_text,
            )),
        ]

        # Model cascade: primary Gemma -> secondary Gemma -> Gemini
        gemini_api_key = os.getenv("GEMINI_API_KEY")
        gemma_primary = os.getenv("GEMMA_MODEL", "gemma-4-31b-it")
        gemma_secondary = os.getenv("GEMMA_SECONDARY_MODEL", "gemma-4-26b-a4b-it")
        gemini_model = os.getenv("GEMINI_PRIMARY_MODEL", "gemini-3.1-flash-lite")

        models_to_try = [
            (gemma_primary, "gemma", "gemma-primary"),
            (gemma_secondary, "gemma", "gemma-secondary"),
            (gemini_model, "gemini", "gemini-fallback"),
        ]

        response_text = None

        for model_name, model_tier, tier_label in models_to_try:
            log(f"  Finding {finding_num}: trying model={model_name} ({tier_label})", "STEP")

            def _call_llm():
                llm_instance = model_factory.get_llm(
                    prefer_primary=True, temperature=0, model_name=model_name
                )
                response = llm_instance.invoke(messages)
                text = (
                    "".join(
                        block.get("text", "") if isinstance(block, dict) else str(block)
                        for block in response.content
                    )
                    if isinstance(response.content, list)
                    else str(response.content)
                )
                return text

            result, should_switch = _retry_llm_call(
                _call_llm,
                max_retries=5,
                base_delay=10,
                node_name="section_writer_node",
                tier_label=tier_label,
            )

            if result is not None:
                response_text = result
                log(f"  Finding {finding_num}: success with model={model_name}", "RESULT")
                break
            else:
                log(f"  Finding {finding_num}: model={model_name} exhausted all retries, trying next model", "WARN")

        if response_text is None:
            log(f"  Finding {finding_num}: ALL models exhausted, returning empty blocks", "ERROR")
            return finding_num, []

        log(f"  Finding {finding_num} INPUT tokens: {estimate_tokens(finding_text)}", "RESULT")
        log(f"  Finding {finding_num} FULL RESPONSE:\n{len(response_text)}", "RESULT")
        log(f"  Finding {finding_num} response tokens: {estimate_tokens(response_text)}", "RESULT")

        # Parse JSON from response
        try:
            start = response_text.find("[")
            end = response_text.rfind("]") + 1
            if start >= 0 and end > start:
                json_text = response_text[start:end]
                blocks = json.loads(json_text)
            else:
                blocks = json.loads(response_text)
        except (json.JSONDecodeError, ValueError) as e:
            log_error(e, f"Failed to parse JSON from finding {finding_num} response")
            blocks = []

        # Enrich blocks with source metadata from the finding text
        source_title = finding_text.split("Title: ")[1].split("\n")[0] if "Title: " in finding_text else ""
        source_url = finding_text.split("URL: ")[1].split("\n")[0] if "URL: " in finding_text else ""
        for block in blocks:
            if not block.get("source_id"):
                block["source_id"] = f"source_{finding_num}"
            if not block.get("source_url") and source_url:
                block["source_url"] = source_url
            if not block.get("source_title") and source_title:
                block["source_title"] = source_title

        return finding_num, blocks
    except Exception as e:
        log(f"  Finding {finding_num} error: {e}", "ERROR")
        return finding_num, []

def section_writer_node(state: ResearchState) -> dict:
    """Write a single section of the research report (isolated, strict scope).

    Phase 1: Processes each Tavily search result individually through Gemma model,
    shredding each page into atomic knowledge blocks (JSON) instead of summarizing.
    Batch size 5 with 5s wait between batches.
    """
    researcher_index = state.get("current_section_index", 0)
    topic = state["topic"]
    toc = state.get("toc", [])

    log_process_start(
        "section_writer_node",
        f"section_index={researcher_index}, topic='{topic}'",
    )

    # --- CHECKPOINT: Skip if all sections already written ---
    run_id = state.get("run_id", "unknown")
    toc = state.get("toc", [])
    if researcher_index >= len(toc) and len(toc) > 0:
        log(f"Section Writer: SKIPPED (all {len(toc)} sections already written)", "STEP")
        return state

    if not toc or researcher_index >= len(toc):
        log(f"Section Writer: no more sections to write", "STEP")
        log_process_end("section_writer_node", "no_more_sections")
        return {
            "section_contents": [],
            "section_summaries": [],
            "atomic_blocks": [],
        }

    section = toc[researcher_index]
    section_title = section["title"]
    section_description = section["description"]
    section_order = section.get("order", researcher_index + 1)
    total_sections = len(toc)

    log(
        f"Section Writer: writing section {section_order}/{total_sections}: '{section_title}'",
        "STEP",
    )

    tavily_key = os.getenv("TAVILY_API_KEY")
    if not tavily_key:
        log_error(ValueError("Missing TAVILY_API_KEY"), "section_writer_node")
        raise ValueError("Missing TAVILY_API_KEY in environment")

    max_results = state.get("search_max_results", 5)
    log_api_call("Tavily", "init", f"max_results={max_results}, search_depth=advanced")
    search_tool = TavilySearchTool(api_key=tavily_key, max_results=max_results)

    # Search for this section's topic
    search_query = f"{topic} {section_title} {section_description}"
    log(f"Section Writer: search query='{search_query}'", "STEP")

    log_api_call("Tavily", "search_many", f"queries=[{search_query}], iteration=1")
    results = search_tool.search_many([search_query])
    log(f"Section Writer: Tavily returned {len(results)} results", "RESULT")

    # Collect findings and sources
    all_findings: List[str] = []
    all_sources: List[dict] = []

    for r in results:
        finding_text = (
            f"Query: {r.get('query', '')}\n"
            f"Title: {r.get('title', '')}\n"
            f"URL: {r.get('url', '')}\n"
            f"Content: {r.get('content', '')}\n"
        )
        finding_tokens = estimate_tokens(finding_text)
        all_findings.append(finding_text)
       
        all_sources.append({
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "query": r.get("query", ""),
        })
        log(f"  Source {len(all_sources)}: tokens={finding_tokens}", "RESULT")

    findings_text = "\n\n".join(all_findings) if all_findings else "No findings gathered."
    findings_text_tokens = estimate_tokens(findings_text)
    log(
        f"Section Writer: total findings_tokens={findings_text_tokens} (total for {len(all_findings)} findings)",
        "RESULT",
    )

    # --- Process each finding individually through Gemma model (Atomic Extraction) ---
    gemma_model_name = os.getenv("GEMMA_MODEL", "gemma-4-31b-it")
    log(f"Gemma model: {gemma_model_name}", "STEP")

    llm = model_factory.get_llm(prefer_primary=True, temperature=0, model_name=gemma_model_name)

    batch_size = 5
    total_findings = len(all_findings)

    log(f"Processing {total_findings} findings in batches of {batch_size}", "STEP")
    log(f"Wait between batches: 5s", "STEP")

    all_atomic_blocks: List[dict] = []

    for batch_idx in range(total_findings // batch_size + (1 if total_findings % batch_size else 0)):
        start_idx = batch_idx * batch_size
        end_idx = min(start_idx + batch_size, total_findings)
        batch_findings = all_findings[start_idx:end_idx]

        print(f"\n{'='*60}")
        print(f"BATCH {batch_idx + 1} (findings {start_idx + 1}-{end_idx})")
        print(f"{'='*60}\n")

        # Process findings in this batch simultaneously
        with ThreadPoolExecutor(max_workers=len(batch_findings)) as executor:
            futures = {
                executor.submit(
                    extract_atomic_blocks,
                    finding,
                    start_idx + j + 1,
                    llm,
                ): start_idx + j + 1
                for j, finding in enumerate(batch_findings)
            }
            for future in as_completed(futures):
                finding_num, blocks = future.result()
                if not blocks:
                    print(f"  Finding {finding_num} failed: no blocks extracted")
                    continue
                print(f"  Finding {finding_num}: extracted {len(blocks)} atomic blocks")
                all_atomic_blocks.extend(blocks)

        # Wait between batches (except after last batch)
        if end_idx < total_findings:
            wait_time = 5
            print(f"\nWaiting {wait_time}s before next batch...")
            log(f"Waiting {wait_time}s before next batch", "STEP")
            time.sleep(wait_time)

    # Build section content from atomic blocks (verbatim, no summarization)
    section_content_parts: List[str] = []
    for i, block in enumerate(all_atomic_blocks):
        verbatim = block.get("verbatim", "")
        canonical_ref = block.get("canonical_ref", "")
        source_title = block.get("source_title", "")
        source_url = block.get("source_url", "")

        part = f"### Atomic Block {i + 1}\n"
        if canonical_ref:
            part += f"**Reference:** {canonical_ref}\n"
        if verbatim:
            part += f"{verbatim}\n"
        if source_url:
            part += f"**Source:** {source_title} - {source_url}\n"
        section_content_parts.append(part)

    section_content = "\n\n---\n\n".join(section_content_parts)

    log(f"Section Writer: section generated, length={len(section_content)} chars", "RESULT")
    log(f"Section Writer: total atomic blocks={len(all_atomic_blocks)}", "RESULT")

    # Return only NEW items; LangGraph Annotated reducer (operator.add) appends them to state.
    # (Do NOT pre-accumulate here, or items get duplicated.)
    existing_accumulated_sources = state.get("_accumulated_sources", [])

    result_state = {
        **state,
        "section_contents": [section_content],
        "section_summaries": [""],
        "atomic_blocks": all_atomic_blocks,
        "_accumulated_sources": existing_accumulated_sources + all_sources,
        "current_section_index": researcher_index + 1,
    }

    log_process_end(
        "section_writer_node", f"section={section_order}, content_length={len(section_content)}, blocks={len(all_atomic_blocks)}"
    )

    # --- CHECKPOINT: Save state after completion ---
    save_checkpoint(run_id, "section_writer", result_state)

    return result_state
