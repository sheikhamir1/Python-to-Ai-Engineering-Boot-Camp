"""Category 4 — Server Lifecycle: FastAPI Integration Example

Problem:
    I need to mount a FastMCP server inside an existing FastAPI application
    so both share one process and one startup/shutdown lifecycle.

This file demonstrates:
    - Defining a FastMCP lifespan (connection pool + config)
    - Defining a separate FastAPI app lifespan (app-level setup)
    - Combining them with ``combine_lifespans`` so both run on startup
    - Mounting the MCP ASGI app so the endpoint is reachable
    - Tools reading shared state from the MCP lifespan context

Run it with:
    python category4_fastapi_app.py
Then connect a client to http://127.0.0.1:8126/mcp
"""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastmcp import Context, FastMCP
from fastmcp.server.lifespan import lifespan
from fastmcp.utilities.lifespan import combine_lifespans

# ---------------------------------------------------------------------------
# MCP server lifespan — opens a pool, loads config
# ---------------------------------------------------------------------------
@lifespan
async def mcp_lifespan(server: FastMCP) -> dict:
    """Open a (simulated) connection pool and load config for the MCP server.

    Args:
        server: The FastMCP server instance.

    Yields:
        A dict with ``pool`` and ``config`` keys.
    """
    print("[mcp_lifespan] Opening pool + loading config...")
    pool = {"size": 4, "active": 0, "closed": False}
    config = {"max_retries": 3, "analysis_mode": "standard"}
    await asyncio.sleep(2)
    pool["ready"] = True
    try:
        yield {"pool": pool, "config": config}
    finally:
        print("[mcp_lifespan] Closing pool...")
        pool["closed"] = True


mcp = FastMCP("fastapi-integrated-server", lifespan=mcp_lifespan)


@mcp.tool()
async def status(ctx: Context) -> dict:
    """Report pool + config state from the MCP lifespan context.

    Args:
        ctx: The MCP ``Context`` (injected, not user-supplied).

    Returns:
        A dict with pool and config state.
    """
    pool = ctx.lifespan_context.get("pool", {})
    config = ctx.lifespan_context.get("config", {})
    return {
        "pool_size": pool.get("size"),
        "pool_ready": pool.get("ready"),
        "pool_closed": pool.get("closed"),
        "analysis_mode": config.get("analysis_mode"),
    }


# ---------------------------------------------------------------------------
# FastAPI app lifespan — app-level setup (DB, caches, etc.)
# ---------------------------------------------------------------------------


@asynccontextmanager
async def app_lifespan(app: FastAPI):
    """FastAPI-level startup/shutdown (independent of MCP).

    Args:
        app: The FastAPI application instance.

    Yields:
        None — FastAPI-style lifespan.
    """
    print("[app_lifespan] FastAPI app starting...")
    yield
    print("[app_lifespan] FastAPI app stopping...")


# ---------------------------------------------------------------------------
# Combine both lifespans and mount the MCP ASGI app.
# ``mcp.http_app()`` exposes the MCP protocol at ``/mcp`` by default, so we
# mount it at the root to keep that path.
# ---------------------------------------------------------------------------
mcp_app = mcp.http_app()
app = FastAPI(lifespan=combine_lifespans(app_lifespan, mcp_app.lifespan))


@app.get("/health")
async def health() -> dict:
    """Simple health check endpoint for load balancers."""
    return {"status": "ok"}

app.mount("/", mcp_app)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8126, log_level="info")
