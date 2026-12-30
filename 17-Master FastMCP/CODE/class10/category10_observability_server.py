"""Category 10 — Middleware, Caching & Observability: "Observability-Ready Server"

Problem:
    I need cross-cutting behavior — logging every request, rate-limiting
    abusive clients, caching expensive results, handling errors consistently,
    measuring performance — without touching every tool.

This file is the SERVER part.  It demonstrates:
    - Built-in middleware: Logging, Timing, RateLimiting, ErrorHandling,
      ResponseCaching, ResponseLimiting
    - A custom ``AuditMiddleware`` (on_call_tool, on_list_tools, on_request)
    - A slow cached tool to prove caching
    - A flaky tool to prove error handling + retry

Run it with:
    fastmcp run category10_observability_server.py

Caching:-
Caching is the practice of storing frequently accessed Data / expensive to compute Data In Temporary Storage Layer (Which is Actully In RAM) so that in the future it can be servered directly from that storage and Not from the API so it will be must faster in response.

Cache HIT :- Requested Date is found In the cache. (profile -> cache -> User = HIT)
Cache MISS:- Requested Date is NOT found In the Cache (Profile -> cache -> API -> RESPONSE = MISS)
TTL :- SET Expiration Time After Which A Cache Item Is Automatically Delete from Memory To keep new Fresh data

LRU = Least Recently Used
LFU = Least Frequently Used
FIFO = First in , First Out
"""

from __future__ import annotations

import logging
import random
import time
from typing import Annotated, Any

from fastmcp import FastMCP

from fastmcp.server.middleware import Middleware, MiddlewareContext
from fastmcp.server.middleware.caching import ResponseCachingMiddleware
from fastmcp.server.middleware.error_handling import ErrorHandlingMiddleware, RetryMiddleware
from fastmcp.server.middleware.logging import LoggingMiddleware
from fastmcp.server.middleware.rate_limiting import SlidingWindowRateLimitingMiddleware
from fastmcp.server.middleware.response_limiting import ResponseLimitingMiddleware
from fastmcp.server.middleware.timing import TimingMiddleware

mcp = FastMCP("observability-server")

# ---------------------------------------------------------------------------
# Built-in middleware stack (order matters: outermost first)
# ---------------------------------------------------------------------------

mcp.add_middleware(LoggingMiddleware(log_level=logging.INFO, include_payloads=False))
mcp.add_middleware(TimingMiddleware())
mcp.add_middleware(SlidingWindowRateLimitingMiddleware(max_requests=20, window_minutes=1))
mcp.add_middleware(ErrorHandlingMiddleware(include_traceback=False, transform_errors=True))
mcp.add_middleware(RetryMiddleware(max_retries=3, base_delay=0.05, retry_exceptions=(RuntimeError,)))
mcp.add_middleware(
    ResponseCachingMiddleware(
        call_tool_settings={"ttl": 60, "included_tools": ["slow_compute"]},
    )
)
mcp.add_middleware(ResponseLimitingMiddleware(max_size=5000))


# ---------------------------------------------------------------------------
# Custom middleware: audit log of tool calls
# ---------------------------------------------------------------------------


class AuditMiddleware(Middleware):
    """Record every tool call and tool listing for audit purposes.

    Custom middleware subclasses ``Middleware`` and overrides the hooks it
    cares about.  ``on_call_tool`` wraps tool execution; ``on_list_tools``
    wraps listing; ``on_request`` wraps any request.
    """

    def __init__(self) -> None:
        self.audit: list[dict[str, Any]] = []

    async def on_call_tool(self, context: MiddlewareContext, call_next):
        tool_name = getattr(context.message, "name", "?")
        self.audit.append({"event": "call_tool", "tool": tool_name})
        try:
            result = await call_next(context)
            self.audit[-1]["status"] = "ok"
            return result
        except Exception as exc:
            self.audit[-1]["status"] = "error"
            self.audit[-1]["error"] = str(exc)
            raise

    async def on_list_tools(self, context: MiddlewareContext, call_next):
        self.audit.append({"event": "list_tools"})
        return await call_next(context)

    async def on_request(self, context: MiddlewareContext, call_next):
        return await call_next(context)


audit = AuditMiddleware()
mcp.add_middleware(audit)


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------


@mcp.tool()
def fast_echo(text: Annotated[str, "Text to echo"]) -> str:
    """Echo text instantly (not cached)."""
    return f"echo: {text}"


@mcp.tool()
def slow_compute(n: Annotated[int, "Input number"]) -> int:
    """A slow, cached computation.

    Sleeps 0.3s then returns n*n.  The second identical call is served
    from the response cache (see TimingMiddleware logs: ~0ms).
    """
    time.sleep(0.3)
    return n * n


_flaky_counter = {"n": 0}


@mcp.tool()
def flaky_tool() -> str:
    """Fails the first two calls, succeeds on the third.

    Demonstrates ``RetryMiddleware`` + ``ErrorHandlingMiddleware``.  In
    production you'd retry on transient errors (timeouts, connection drops).
    """
    _flaky_counter["n"] += 1
    if _flaky_counter["n"] < 3:
        raise RuntimeError(f"transient failure #{_flaky_counter['n']}")
    return "success after retries"


@mcp.tool()
def big_output() -> str:
    """Return a large string to trigger response limiting."""
    return "A" * 10000


@mcp.tool()
def audit_log() -> list[dict[str, Any]]:
    """Return the in-memory audit trail collected by AuditMiddleware."""
    return audit.audit


if __name__ == "__main__":
    mcp.run()
