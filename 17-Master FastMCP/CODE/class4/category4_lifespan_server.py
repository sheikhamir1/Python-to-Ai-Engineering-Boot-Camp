"""Category 4 — Server Lifecycle: Lifespans & Teardown: "Configured Analysis Server"

PHASE 2 - SERVER ARCHITECTURE: Lifecycle, Composition & Transformation

Problem:
    I need to initialize a database connection, load ML models, or set up
    credentials when the server starts, and clean up when it stops.  These
    should run once, not per request.

This file is the SERVER part.  It demonstrates:
    - Defining a lifespan with ``@lifespan`` + ``try/finally`` for cleanup
    - Yielding a context dict and reading it in tools via
      ``ctx.lifespan_context``
    - Composing multiple lifespans with the ``|`` operator 
    - Wrapping a legacy ``@asynccontextmanager`` lifespan with
      ``ContextManagerLifespan`` for backwards compatibility
    - Tools that read shared state (connection pool, config) from the
      lifespan context

Run it with:
    fastmcp run category4_lifespan_server.py


What is Server Lifecycle?
Server Lifecycle refers to the different stages a server goes through during its existence, from the moment it starts until the moment it shuts down.

The server starts.
It establishes a database connection.
It loads the ML model into memory.
It loads application configuration.
It starts accepting requests.
Users interact with the application.
The server shuts down.
It closes database connections and releases resources.
"""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from typing import Annotated, Any

from fastmcp import Context, FastMCP
from fastmcp.server.lifespan import (
    ContextManagerLifespan,
    lifespan,
)

# ---------------------------------------------------------------------------
# Lifespan 1 — simulated connection pool
# ---------------------------------------------------------------------------


@lifespan
async def pool_lifespan(server: FastMCP[Any]) -> Any:
    """Open a (simulated) connection pool on startup and close it on teardown.

    The ``try/finally`` guarantees that the pool is released even if the
    server crashes mid-run.  The yielded dict becomes part of the lifespan
    context that every tool can read via ``ctx.lifespan_context``.

    Args:
        server: The FastMCP server instance (injected by the framework).

    Yields:
        A dict with a ``pool`` key holding the connection pool handle.
    """
    print("[pool_lifespan] Opening connection pool...")
    # pool = {"size": 5, "active": 0, "closed": False}
    pool = {"size": 5, "active": 0, "closed": False}

    try:
        # Simulate an async setup (e.g. await db.connect()).
        await asyncio.sleep(2)
        print("db.connect() Starts!")

        pool["ready"] = True
        yield {"pool": pool}
    finally:
        # Teardown: runs once when the server (or in-memory client) exits.
        print("[pool_lifespan] Closing connection pool...")
        pool["closed"] = True
        pool["active"] = 0


# ---------------------------------------------------------------------------
# Lifespan 2 — config loader
# ---------------------------------------------------------------------------


@lifespan
async def config_lifespan(server: FastMCP[Any]) -> Any:
    """Load configuration once at startup and expose it via lifespan context.

    Keeping config loading in a lifespan (rather than re-reading the file on
    every tool call) avoids repeated I/O and guarantees a consistent view
    across all requests.

    Args:
        server: The FastMCP server instance (injected by the framework).

    Yields:
        A dict with a ``config`` key holding the loaded settings.
    """
    print("[config_lifespan] Loading configuration...")
    config = {
        "max_retries": 3,
        "timeout_seconds": 60,
        "analysis_mode": "standard",
    }
    await asyncio.sleep(2)
    yield {"config": config}
    print("[config_lifespan] Config lifespan exiting.")


# ---------------------------------------------------------------------------
# Legacy lifespan — @asynccontextmanager style (backwards compatible)
# ---------------------------------------------------------------------------


@asynccontextmanager
async def legacy_audit_lifespan(server: FastMCP[Any]) -> Any:
    """Legacy-style lifespan using ``@asynccontextmanager``.

    FastMCP's ``@lifespan`` decorator is the modern, composable form.  To
    reuse an existing ``@asynccontextmanager`` lifespan (e.g. migrated from
    FastMCP 2.x or the raw MCP SDK), wrap it with ``ContextManagerLifespan``
    so it participates in ``|`` composition.

    Args:
        server: The FastMCP server instance.

    Yields:
        A dict with an ``audit_log`` key.
    """
    print("[legacy_audit_lifespan] Starting audit logger...")
    audit_log: list[str] = []
    
    try:
        yield {"audit_log": audit_log}
    finally:
        print("audit_log", audit_log)
        print(f"[legacy_audit_lifespan] Flushing {len(audit_log)} audit entries.")


# ---------------------------------------------------------------------------
# Compose all three lifespans into one.
# ``pool_lifespan | config_lifespan`` runs them in order on enter and
# reverse order on exit.  Results are shallow-merged into a single dict.
# ContextManagerLifespan bridges the legacy asynccontextmanager form.
# ---------------------------------------------------------------------------
composed_lifespan = (
    pool_lifespan | config_lifespan | ContextManagerLifespan(legacy_audit_lifespan)
)
mcp = FastMCP("analysis-server", lifespan=composed_lifespan)

"""
{
    "pool": {
        "size": 5,
        "active": 0,
        "closed": False,
        "ready": True,
    },
    "config": {
        "max_retries": 3,
        "timeout_seconds": 60,
        "analysis_mode": "standard"
    },
    "audit_log": []
}
"""

# ---------------------------------------------------------------------------
# Tools — read shared state from ctx.lifespan_context
# ---------------------------------------------------------------------------

@mcp.tool()
async def analyze(
    dataset: Annotated[str, "Name of the dataset to analyse"],
    ctx: Context,
) -> dict[str, Any]:
    """Run an analysis over *dataset* using the shared connection pool.

    The pool and config are **not** passed by the client — they live in the
    server's lifespan context, initialised once at startup.  This keeps tool
    signatures clean and avoids per-request setup cost.

    Args:
        dataset: Name of the dataset to analyse.
        ctx: The MCP ``Context`` (injected, not user-supplied).

    Returns:
        A dict with the analysis outcome and the pool/config used.
    """
    pool = ctx.lifespan_context.get("pool", {})
    config = ctx.lifespan_context.get("config", {})
    audit_log = ctx.lifespan_context.get("audit_log", [])

    # Simulate borrowing a connection from the pool.
    pool["active"] = pool.get("active", 0) + 1
    await ctx.info(
        f"Analysing '{dataset}' with pool size {pool.get('size')} "
        f"(mode={config.get('analysis_mode')})"
    )

    await asyncio.sleep(2)  # simulate work

    result = {
        "dataset": dataset,
        "mode": config.get("analysis_mode"),
        "max_retries": config.get("max_retries"),
        "pool_size": pool.get("size"),
        "connections_active": pool["active"],
    }
    audit_log.append(f"analyzed:{dataset}")
    pool["active"] -= 1
    return result


@mcp.tool(annotations={"readOnlyHint": True})
async def pool_status(ctx: Context) -> dict[str, Any]:
    """Report the current state of the shared connection pool.

    Useful for health checks and for verifying that the lifespan set up the
    pool correctly.

    Args:
        ctx: The MCP ``Context`` (injected, not user-supplied).

    Returns:
        The pool dict from the lifespan context.
    """
    pool = ctx.lifespan_context.get("pool", {})
    return {
        "size": pool.get("size"),
        "active": pool.get("active"),
        "ready": pool.get("ready"),
        "closed": pool.get("closed"),
    }


@mcp.tool(annotations={"readOnlyHint": True})
async def get_config(ctx: Context) -> dict[str, Any]:
    """Return the configuration loaded by the config lifespan.

    Args:
        ctx: The MCP ``Context`` (injected, not user-supplied).

    Returns:
        The config dict from the lifespan context.
    """
    return ctx.lifespan_context.get("config", {})


@mcp.resource("config://app")
def app_config() -> dict[str, Any]:
    """Return the application configuration as a resource.

    Mirrors the config loaded by the lifespan so clients can read it both
    as a tool result and as a resource.
    """
    return {"max_retries": 3, "timeout_seconds": 60, "analysis_mode": "standard"}


if __name__ == "__main__":
    mcp.run()
