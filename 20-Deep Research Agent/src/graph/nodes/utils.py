"""
Shared utilities for the deep research agent graph nodes.

Contains:
- _extract_text_from_messages: Extract plain text from LLM messages
- _extract_text: Extract plain text from LLM content
- SYSTEM_PROMPT: System prompt for research processing
- process_single_finding: Process a single finding through an LLM
- safe_print: Safely encode text for terminal output
- _llm_with_fallback: Call an LLM with automatic fallback based on model tier
- _classify_error: Classify LLM error type from exception message
- _retry_llm_call: Retry LLM call with error-based backoff logic
"""
from typing import List, Dict, Any, Tuple, Optional
import os
import time
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai.chat_models import ChatGoogleGenerativeAI
from langchain_google_genai.chat_models import GoogleAPIError
from src.utils.logger import log, estimate_tokens, log_token_usage, log_state_change, log_api_call, log_error
from src.agents.factory import get_llm, model_factory


def _classify_error(error: Exception) -> str:
    """Classify the error type based on the exception message.

    Returns one of:
    - 'rate_limit_exceeded': per-minute/per-second limit, wait and retry
    - 'quota_exceeded': daily quota exceeded, switch model immediately
    - 'too_many_requests': too many requests in short period, wait and retry
    - 'other_429': other 429 error, wait and retry
    - 'other_error': non-429 error, wait and retry
    """
    msg = str(error).lower()
    if "rate_limit_exceeded" in msg:
        return "rate_limit_exceeded"
    elif "quota_exceeded" in msg:
        return "quota_exceeded"
    elif "too_many_requests" in msg:
        return "too_many_requests"
    elif "429" in msg:
        return "other_429"
    else:
        return "other_error"


def _retry_llm_call(
    call_func,
    max_retries: int = 5,
    base_delay: int = 10,
    node_name: str = "unknown",
    tier_label: str = "gemini",
):
    """Retry an LLM call with error-based backoff logic.

    Rules:
    - rate_limit_exceeded: wait and retry, don't switch model
    - quota_exceeded: switch model immediately (no retry, return switch=True)
    - too_many_requests: wait and retry, don't switch model
    - other_429: wait and retry
    - other_error: wait and retry

    Returns (result, should_switch_model) tuple.
    - result: LLM response if successful, None if all retries exhausted
    - should_switch_model: True if caller should switch to secondary model
    """
    last_error = None

    for attempt in range(max_retries):
        try:
            result = call_func()
            return result, False  # Success, no switch needed
        except Exception as e:
            last_error = e
            error_type = _classify_error(e)

            log_error(
                e,
                f"{tier_label} attempt {attempt + 1}/{max_retries} failed in node={node_name}, error_type={error_type}",
            )

            # quota_exceeded: switch model immediately, no retry
            if error_type == "quota_exceeded":
                log(
                    f"{tier_label}: quota_exceeded detected, switching model immediately",
                    "WARN",
                )
                return None, True  # Signal to switch model

            # All other errors: wait and retry
            if attempt < max_retries - 1:
                wait_time = base_delay + (attempt * 5)  # 10s, 15s, 20s, 25s, 30s
                log(
                    f"{tier_label}: {error_type} detected, waiting {wait_time}s before retry {attempt + 2}/{max_retries}",
                    "WARN",
                )
                time.sleep(wait_time)

    # All retries exhausted
    log(
        f"{tier_label}: all {max_retries} retries exhausted, switching model",
        "ERROR",
    )
    return None, True  # Signal to switch model


def _extract_text_from_messages(messages) -> str:
    """Extract plain text content from a list of LangChain messages for token counting."""
    parts = []
    for msg in messages:
        content = getattr(msg, "content", "")
        if isinstance(content, list):
            parts.append(
                "".join(
                    block.get("text", "") if isinstance(block, dict) else str(block)
                    for block in content
                )
            )
        else:
            parts.append(str(content))
    return "\n".join(parts)


def _extract_text(content) -> str:
    """Extract plain text from LLM content (handles list-of-blocks format)."""
    if isinstance(content, list):
        return "".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in content
        )
    return str(content)


SYSTEM_PROMPT = """You are a research assistant. Your job is to process search result findings and keep ALL relevant information. NEVER summarize or condense.

CRITICAL RULES:
1. NEVER skip or remove any information related to the query, title, or description. Keep every fact, detail, quote, hadith, Quranic verse, statistic, and data point.
2. NEVER summarize or condense the content. Do not shorten, paraphrase, or compress anything for brevity.
3. Remove ONLY clearly irrelevant or duplicate information. Do not remove anything that is relevant to the research topic.
4. Structure the output clearly with headings and bullet points — but preserve all content underneath.
5. Preserve all source URLs and citations exactly as provided.
6. If the content is in Arabic, Urdu, or any other language, keep it as-is — do not translate.
7. Copy content verbatim where possible. Do not rewrite in your own words.
8. Your only job is to structure and format — never to reduce, condense, or leave anything out.

Output format:
- Title: <section title>
- Source: <URL>
- Key Facts: <bullet points of ALL important facts from the content — every single one>
- Full Details: <ALL remaining content, organized by topic — nothing left out>
- Citations: <list all URLs referenced>

Do not omit anything relevant to the research topic. Your output should be as long as or longer than the input content."""


def safe_print(text: str) -> str:
    """Safely encode text for Windows terminal (cp1252)."""
    return text.encode("ascii", errors="replace").decode("ascii")


def process_single_finding(
    finding_text: str, finding_num: int, llm: ChatGoogleGenerativeAI
) -> tuple[int, str]:
    """Send a single finding to the LLM model and return (finding_num, response_text)."""
    try:
        log(f"  Finding {finding_num} INPUT (raw data):\n{len(finding_text)}", "RESULT")
        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=finding_text),
        ]
        response = llm.invoke(messages)
        response_text = (
            "".join(
                block.get("text", "") if isinstance(block, dict) else str(block)
                for block in response.content
            )
            if isinstance(response.content, list)
            else str(response.content)
        )
        log(f"  Finding {finding_num} INPUT tokens: {estimate_tokens(finding_text)}", "RESULT")
        log(f"  Finding {finding_num} response tokens: {estimate_tokens(response_text)}", "RESULT")
        log(f"  Finding {finding_num} FULL RESPONSE:\n{len(response_text)}", "RESULT")
        return finding_num, response_text
    except Exception as e:
        log(f"  Finding {finding_num} error: {e}", "ERROR")
        return finding_num, f"ERROR: {e}"


def _llm_with_fallback(
    messages,
    structured_output=None,
    model_tier: str = "gemini",
    node_name: str = "unknown",
    temperature: float = 0.7,
    max_tokens: Optional[int] = None,
):
    """
    Call an LLM with automatic fallback based on model tier.

    Parameters
    ----------
    messages : list
        List of LangChain messages (SystemMessage, HumanMessage, etc.)
    structured_output : Pydantic model class, optional
        If provided, LLM output will be structured to this schema.
    model_tier : str, optional
        Which model tier to use:
        - "gemini": Gemini 3.1/3.5 Flash Lite (large input/output, aggregator & writer)
        - "groq": Groq model (small input/output, planner & researcher reflect/summary)
        Defaults to "gemini".
    node_name : str, optional
        Name of the calling node for logging.

    Returns
    -------
    LLM response object.
    """
    last_error = None
    model_used = None

    # Build input text for token counting
    input_text = _extract_text_from_messages(messages)
    input_tokens = estimate_tokens(input_text)

    def _log_and_return(result, used_model: str, tier_label: str):
        """Helper to log token usage and state change before returning."""
        nonlocal model_used
        model_used = used_model
        # Extract output text: handle both LangChain response (.content) and structured output (Pydantic model)
        if hasattr(result, "content"):
            output_text = _extract_text(result.content)
        elif hasattr(result, "model_dump"):
            output_text = str(result.model_dump())
        else:
            output_text = str(result)
        output_tokens = estimate_tokens(output_text)
        log_token_usage(node_name, input_text, output_text)
        log_state_change("model_in_use", None, used_model)
        return result

    if model_tier == "gpt-oss":
        # Use Groq model for small input/output tasks
        groq_model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

        def _call_groq_primary():
            llm = get_llm(prefer_primary=True, temperature=temperature, max_tokens=max_tokens)
            log_api_call(
                "Groq",
                "generate_content",
                f"model={groq_model}, node={node_name}, tier=groq, input_tokens={input_tokens}",
            )
            if structured_output is not None:
                llm = llm.with_structured_output(structured_output)
            result = llm.invoke(messages)
            return _log_and_return(result, groq_model, "groq")

        result, should_switch = _retry_llm_call(
            _call_groq_primary,
            max_retries=5,
            base_delay=10,
            node_name=node_name,
            tier_label="groq",
        )
        if result is not None:
            return result
        last_error = Exception("Groq primary exhausted all retries")

        # Fallback to Gemini secondary if groq fails
        def _call_gemini_secondary():
            llm = model_factory.switch_to_secondary(temperature=temperature, max_tokens=max_tokens)
            model_used = model_factory.get_current_model()
            log_api_call(
                "Gemini",
                "generate_content",
                f"model={model_used}, node={node_name}, fallback_from_groq, input_tokens={input_tokens}",
            )
            if structured_output is not None:
                llm = llm.with_structured_output(structured_output)
            result = llm.invoke(messages)
            return _log_and_return(result, model_used, "gemini")

        result, should_switch = _retry_llm_call(
            _call_gemini_secondary,
            max_retries=5,
            base_delay=10,
            node_name=node_name,
            tier_label="gemini",
        )
        if result is not None:
            return result
        last_error = Exception("Gemini secondary exhausted all retries")
    else:
        # Use Gemini (primary -> secondary fallback)

        def _call_gemini_primary():
            llm = get_llm(prefer_primary=True, temperature=temperature, max_tokens=max_tokens)
            model_used = model_factory.get_current_model()
            log_api_call(
                "Gemini",
                "generate_content",
                f"model={model_used}, node={node_name}, tier=gemini, prefer_primary=True, input_tokens={input_tokens}",
            )
            if structured_output is not None:
                llm = llm.with_structured_output(structured_output)
            result = llm.invoke(messages)
            return _log_and_return(result, model_used, "gemini")

        result, should_switch = _retry_llm_call(
            _call_gemini_primary,
            max_retries=5,
            base_delay=10,
            node_name=node_name,
            tier_label="gemini",
        )
        if result is not None:
            return result
        last_error = Exception("Gemini primary exhausted all retries")

        def _call_gemini_secondary():
            llm = model_factory.switch_to_secondary(temperature=temperature, max_tokens=max_tokens)
            model_used = model_factory.get_current_model()
            log_api_call(
                "Gemini",
                "generate_content",
                f"model={model_used}, node={node_name}, tier=gemini, fallback=True, input_tokens={input_tokens}",
            )
            if structured_output is not None:
                llm = llm.with_structured_output(structured_output)
            result = llm.invoke(messages)
            return _log_and_return(result, model_used, "gemini")

        result, should_switch = _retry_llm_call(
            _call_gemini_secondary,
            max_retries=5,
            base_delay=10,
            node_name=node_name,
            tier_label="gemini",
        )
        if result is not None:
            return result
        last_error = Exception("Gemini secondary exhausted all retries")

    # Both models failed
    raise last_error