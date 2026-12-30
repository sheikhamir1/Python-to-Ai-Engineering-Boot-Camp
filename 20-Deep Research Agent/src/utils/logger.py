import os
from datetime import datetime
from typing import Any, Optional, Dict

LOGS_DIR = "logs"
VERBOSE = True  # Single control parameter: True = print to terminal, False = silent terminal (file logging always on)

# Token tracking accumulator (session-level)
_token_tracker: Dict[str, Dict[str, int]] = {}


def set_verbose(value: bool) -> None:
    """Set the global verbose flag. Controls terminal output only; file logging always stays on."""
    global VERBOSE
    VERBOSE = bool(value)


def is_verbose() -> bool:
    return VERBOSE


def estimate_tokens(text: str) -> int:
    """Estimate token count from character count.
    
    Approximation: 1 token ≈ 4 characters for English text.
    This is a rough estimate, not exact tokenizer count.
    """
    if not text:
        return 0
    return max(1, len(text) // 4)


def get_token_tracker() -> Dict[str, Dict[str, int]]:
    """Return the session-level token tracker dict."""
    return _token_tracker


def reset_token_tracker() -> None:
    """Reset the session-level token tracker."""
    _token_tracker.clear()


def _accumulate_tokens(node_name: str, input_tokens: int, output_tokens: int) -> None:
    """Accumulate token usage per node in the session tracker."""
    if node_name not in _token_tracker:
        _token_tracker[node_name] = {"input": 0, "output": 0, "total": 0, "calls": 0}
    _token_tracker[node_name]["input"] += input_tokens
    _token_tracker[node_name]["output"] += output_tokens
    _token_tracker[node_name]["total"] += input_tokens + output_tokens
    _token_tracker[node_name]["calls"] += 1


def log_token_usage(node_name: str, input_text: str, output_text: str) -> None:
    """Log token usage for an LLM call: input, output, and total tokens."""
    input_tokens = estimate_tokens(input_text)
    output_tokens = estimate_tokens(output_text)
    total_tokens = input_tokens + output_tokens

    _accumulate_tokens(node_name, input_tokens, output_tokens)

    msg = (
        f"TOKEN USAGE: node={node_name} | "
        f"input_tokens={input_tokens} | "
        f"output_tokens={output_tokens} | "
        f"total_tokens={total_tokens}"
    )
    log(msg, "TOKEN")


def log_token_summary() -> None:
    """Log the session-level token summary across all nodes."""
    if not _token_tracker:
        log("TOKEN SUMMARY: No LLM calls recorded yet.", "TOKEN")
        return

    log("=" * 60, "TOKEN")
    log("TOKEN USAGE SUMMARY (session-level)", "TOKEN")
    log("=" * 60, "TOKEN")
    grand_input = 0
    grand_output = 0
    grand_total = 0
    for node_name, stats in _token_tracker.items():
        grand_input += stats["input"]
        grand_output += stats["output"]
        grand_total += stats["total"]
        log(
            f"  {node_name}: calls={stats['calls']}, "
            f"input={stats['input']}, output={stats['output']}, total={stats['total']}",
            "TOKEN",
        )
    log("-" * 60, "TOKEN")
    log(
        f"  TOTAL: calls={sum(s['calls'] for s in _token_tracker.values())}, "
        f"input={grand_input}, output={grand_output}, total={grand_total}",
        "TOKEN",
    )
    log("=" * 60, "TOKEN")


def _ensure_logs_dir() -> None:
    if not os.path.exists(LOGS_DIR):
        os.makedirs(LOGS_DIR, exist_ok=True)


def _get_log_filename() -> str:
    _ensure_logs_dir()
    today = datetime.now().strftime("%Y%m%d")
    return os.path.join(LOGS_DIR, f"research_{today}.log")


def _write_to_file(message: str) -> None:
    _ensure_logs_dir()
    filename = _get_log_filename()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(filename, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")


def log(message: str, level: str = "INFO", print_to_terminal: Optional[bool] = None) -> None:
    """Log a message to file (always) and optionally to terminal (controlled by VERBOSE)."""
    if print_to_terminal is None:
        print_to_terminal = VERBOSE

    _write_to_file(message)

    if print_to_terminal:
        # Safely print to terminal, replacing unsupported characters
        try:
            print(f"[{level}] {message}")
        except UnicodeEncodeError:
            safe_message = message.encode("ascii", errors="replace").decode("ascii")
            print(f"[{level}] {safe_message}")


def log_process_start(node_name: str, details: str = "") -> None:
    msg = f"PROCESS START: {node_name}"
    if details:
        msg += f" | {details}"
    log(msg, "PROCESS")


def log_process_end(node_name: str, details: str = "") -> None:
    msg = f"PROCESS END: {node_name}"
    if details:
        msg += f" | {details}"
    log(msg, "PROCESS")


def log_api_call(service: str, operation: str, details: str = "") -> None:
    msg = f"API CALL: {service}.{operation}"
    if details:
        msg += f" | {details}"
    log(msg, "API")


def log_state_change(field: str, old_value: Any, new_value: Any) -> None:
    msg = f"STATE CHANGE: {field} = {old_value} -> {new_value}"
    log(msg, "STATE")


def log_error(error: Exception, context: str = "") -> None:
    msg = f"ERROR: {context} | {str(error)}"
    log(msg, "ERROR")


def log_section(title: str) -> None:
    """Print a section separator for readability."""
    separator = "=" * 60
    log(separator, "SECTION", print_to_terminal=VERBOSE)
    log(title, "SECTION", print_to_terminal=VERBOSE)
    log(separator, "SECTION", print_to_terminal=VERBOSE)
