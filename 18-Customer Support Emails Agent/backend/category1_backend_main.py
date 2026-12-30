"""Category 1 - FastAPI application entry point.

Run with:  python -m uvicorn backend.category1_backend_main:app --reload
Swagger:   http://127.0.0.1:8000/docs
"""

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
from backend.category1_backend_routers import router as triage_router


@asynccontextmanager
async def app_lifespan(app: FastAPI):
    yield

mcp_app = None
try:
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "mcp_server", os.path.join(os.path.dirname(os.path.dirname(__file__)), "mcp_server", "category1_mcp_server.py")
    )
    if spec and spec.loader:
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mcp_app = mod.mcp.http_app(path="/")
except Exception as exc:
    print(f"[main] FastMCP load skipped: {exc}")
    mcp_app = None


# FastMCP requires its OWN lifespan to be passed to FastAPI directly (not wrapped),
# otherwise the StreamableHTTP task group is never initialized.
if mcp_app is not None:
    lifespan = mcp_app.lifespan
else:
    lifespan = app_lifespan

app = FastAPI(
    title="Category 1 - Email Triage Backend",
    description="LangGraph email triage served over FastAPI + FastMCP + Streamlit.",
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

app.include_router(triage_router)


@app.get("/health")
def health():
    return {"status": "ok", "category": 1}


if mcp_app is not None:
    app.mount("/mcp", mcp_app)
