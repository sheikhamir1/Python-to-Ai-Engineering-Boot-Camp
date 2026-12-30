"""Category 2 - FastAPI application entry point."""

from __future__ import annotations

import os
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.category2_backend_routers import router as wf_router

mcp_app = None
try:
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "mcp_server", os.path.join(os.path.dirname(os.path.dirname(__file__)), "mcp_server", "category2_mcp_server.py")
    )
    if spec and spec.loader:
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mcp_app = mod.mcp.http_app(path="/")
except Exception as exc:
    print(f"[main] FastMCP load skipped: {exc}")
    mcp_app = None


@asynccontextmanager
async def app_lifespan(app: FastAPI):
    yield


lifespan = mcp_app.lifespan if mcp_app is not None else app_lifespan

app = FastAPI(
    title="Category 2 - Workflows & Agents Backend",
    description="LangGraph workflow patterns + arithmetic agent over FastAPI + FastMCP + Streamlit.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(wf_router)


@app.get("/health")
def health():
    return {"status": "ok", "category": 2}


if mcp_app is not None:
    print("MCP is Mounted Successfully...")
    app.mount("/mcp", mcp_app)
