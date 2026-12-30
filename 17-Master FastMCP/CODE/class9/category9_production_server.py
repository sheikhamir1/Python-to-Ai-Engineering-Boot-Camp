"""Category 9 — HTTP Deployment & Production Hosting: "Production Notes Server"

Problem:
    I need to deploy my server over HTTP so remote clients can connect,
    scale behind a load balancer, protect against DNS rebinding, handle
    long-running SSE streams, and monitor health.  How?

This file is the SERVER part.  It demonstrates:
    - Building an ASGI app with ``mcp.http_app()``
    - A health-check route via ``@mcp.custom_route``
    - Host/origin protection (DNS-rebinding defense)
    - Stateless HTTP mode for horizontal scaling
    - An ``EventStore`` for SSE polling of long-running operations
    - CORS middleware for browser-based MCP clients

Run it with:
    python category9_production_server.py          # direct HTTP server
    # or: uvicorn category9_production_server:app --host 0.0.0.0 --port 8000

ASGI -> async/await


Systemd service configuration
service.msc -> windows

"""

from __future__ import annotations
import asyncio
from typing import Annotated, Any
from starlette.middleware.cors import CORSMiddleware

from fastmcp import Context, FastMCP
from fastmcp.server.event_store import EventStore

mcp = FastMCP("production-notes")


@mcp.tool()
async def process_batch(
    items: Annotated[int, "Number of items to process"],
    ctx: Context,
) -> dict[str, Any]:
    """Simulate a long-running batch job with progress (SSE-friendly).

    Uses ``ctx.report_progress`` so clients receive progress notifications
    over the SSE stream instead of blocking on one request.

    Args:
        items: How many items to process.
        ctx: The MCP ``Context`` (injected).

    Returns:
        A summary dict.
    """
    for i in range(1, items + 1):
        await ctx.report_progress(progress=i, total=items, message=f"processing item {i}")
        await asyncio.sleep(0.5)
    return {"processed": items, "status": "done"}


@mcp.custom_route("/health", methods=["GET"])
async def health(request) -> Any:
    """Health check endpoint for load balancers / orchestrators."""
    from starlette.responses import JSONResponse

    return JSONResponse({"status": "ok", "server": "production-notes"})


@mcp.custom_route("/ready", methods=["GET"])
async def ready(request) -> Any:
    """Readiness check (e.g. DB connected)."""
    from starlette.responses import JSONResponse

    return JSONResponse({"ready": True})


# ---------------------------------------------------------------------------
# Build the ASGI app with production settings.
# ---------------------------------------------------------------------------

event_store = EventStore(max_events_per_stream=100, ttl=3600)

app = mcp.http_app(
    path="/mcp",
    stateless_http=True,            # no server-side session state -> horizontal scale
    host_origin_protection=True,    # DNS-rebinding defense (auto mode)
    event_store=event_store,        # SSE polling for long-running ops
    allowed_origins=["http://localhost:3000", "https://app.example.com"],
)

# CORS for browser-based MCP clients (e.g. a web UI calling /mcp).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://app.example.com"],
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Mcp-Session-Id"],
)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
