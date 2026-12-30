
"""
Category 4 — FastAPI + FastMCP Integration

This file:
1. Imports the existing FastMCP server.
2. Reuses its tools, resources, and composed lifespans.
3. Defines a separate FastAPI lifespan.
4. Combines FastAPI and MCP lifespans.
5. Mounts the MCP ASGI application inside FastAPI.
6. Exposes a FastAPI health endpoint.

Run:
    python category4_fastapi_app.py

FastAPI:
    http://127.0.0.1:8126

Health:
    http://127.0.0.1:8126/health

MCP:
    http://127.0.0.1:8126/mcp
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastmcp.utilities.lifespan import combine_lifespans

# Import the existing MCP server.
# This imports its tools, resources, and composed lifespans.
from category4_lifespan_server import mcp


# ---------------------------------------------------------
# 1. FASTAPI LIFESPAN
# ---------------------------------------------------------

@asynccontextmanager
async def app_lifespan(app: FastAPI):
    """Manage FastAPI application startup and shutdown."""

    print("\n[FastAPI Lifespan] Starting FastAPI application...")

    # FastAPI application runs here
    yield

    print("\n[FastAPI Lifespan] Stopping FastAPI application...")


# ---------------------------------------------------------
# 2. CREATE MCP ASGI APPLICATION
# ---------------------------------------------------------

print("\n[Integration] Creating MCP HTTP application...")

mcp_app = mcp.http_app()


# ---------------------------------------------------------
# 3. CREATE FASTAPI APPLICATION
# ---------------------------------------------------------

print("[Integration] Combining FastAPI and MCP lifespans...")

app = FastAPI(
    title="FastAPI + FastMCP Integration",
    lifespan=combine_lifespans(
        app_lifespan,
        mcp_app.lifespan
    )
)


# ---------------------------------------------------------
# 4. FASTAPI HEALTH ENDPOINT
# ---------------------------------------------------------

@app.get("/health")
async def health() -> dict:
    """Check whether the FastAPI application is responding."""

    return {
        "status": "ok",
        "application": "FastAPI",
        "mcp_integrated": True
    }


# ---------------------------------------------------------
# 5. MOUNT MCP APPLICATION
# ---------------------------------------------------------

app.mount("/", mcp_app)

print("[Integration] MCP application mounted successfully.")


# ---------------------------------------------------------
# 6. START APPLICATION USING UVICORN
# ---------------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    print("\n[Server] Starting FastAPI + MCP backend...")

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8126,
        log_level="info"
    )
