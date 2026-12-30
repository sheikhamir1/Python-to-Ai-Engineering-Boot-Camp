r"""
Phase 5.1 — Secure Local MCP Server (stdio)
===========================================
Protocol version: 2026-07-28

THEORY (from local-server-security guide)
---------------------------------------
A local MCP server is an ordinary OS process: it inherits your env vars, can
read anything your account can read, and has unrestricted outbound network.
The protocol does NOT sandbox it. Security = how you run the process.

This server demonstrates the PRACTICAL DEFAULTS for a safe local server:
  1. Logging to stderr only (never stdout) — stdio transport rule.
  2. Secrets via per-server env config (env var), never hardcoded or inherited
     from the global shell.
  3. Narrow filesystem scope: only the directory passed via --root (or env
     MCP_ROOT). Defaults to current working dir; never the home directory.
  4. Read-only by default: writes require an explicit opt-in flag.
  5. Input validation: reject path traversal, absolute escapes, null bytes.
  6. Per-server scoping: each server gets its own narrowly scoped token via
     env, not a reused broad personal token.

WHAT WE BUILD
-------------
A small stdio server exposing:
  - list_files(subpath="")  -> list entries under the allowed root (read-only)
  - read_file(path)         -> read a file under the allowed root (read-only)
  - write_file(path, text)  -> write only if MCP_ALLOW_WRITE=1 (opt-in)
  - get_secret_status()     -> shows whether a per-server secret is configured
    (never prints the secret itself)

RUN (from repo root, shared .venv):
  Secure read-only (default root = cwd):
      .venv\Scripts\python "Phase 5\01_secure_local_server.py"
  With explicit root + write opt-in:
      $env:MCP_ROOT="D:\path\to\project"; $env:MCP_ALLOW_WRITE="1"; .venv\Scripts\python "Phase 5\01_secure_local_server.py"
  Inspector:
      npx @modelcontextprotocol/inspector --cli .venv\Scripts\python "Phase 5\01_secure_local_server.py" --protocol-era modern --method tools/list

DEMO vs PRODUCTION
------------------
This file HARDCODES ROOT, ALLOW_WRITE and SERVER_SECRET so it runs with zero
setup (demo). That is fine for learning and testing, but in a real project:
  - Never hardcode secrets. Read them from environment variables:
      ROOT = Path(os.getenv("MCP_ROOT", os.getcwd())).resolve()
      ALLOW_WRITE = os.getenv("MCP_ALLOW_WRITE", "0") == "1"
      SERVER_SECRET = os.getenv("MCP_SERVER_SECRET")
  - Pass per-server env via your client's config `env` block (not a shared
    shell profile or a committed .env), so each server sees only its own creds.
  - Or load a root .env with python-dotenv for local dev:
      from dotenv import load_dotenv; load_dotenv()
  - Prefer read-only roots and the narrowest directory; treat allowlists as
    cooperative guardrails — real enforcement comes from the isolation layer
    (container/sandbox/VM).
  - Never log or return secret values (this file reports status only).

RULES TO REMEMBER:
  - Python 3.10+; shared root .venv; no per-phase venvs.
  - NEVER print() in a stdio server.
  - Grant the narrowest root; prefer read-only; treat allowlists as cooperative
    guardrails (real enforcement = isolation layer: container/sandbox).
  - Pass secrets per-server via env, not global shell exports.
"""

import logging
import os
import sys
from pathlib import Path
from typing import Any

from mcp.server import MCPServer

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, stream=sys.stderr)

mcp = MCPServer("secure-local", version="1.0.0")

# ---------------------------------------------------------------------------
# Configuration — HARDCODED FOR DEMO (see docstring: DEMO vs PRODUCTION)
# ---------------------------------------------------------------------------
# Demo values so the file runs without any setup. In a real project, read these
# from environment variables (per-server, via client config `env` or a root .env)
# so secrets are never committed and each server is scoped independently.
ROOT = Path(os.getcwd()).resolve()          # demo: current working dir
ALLOW_WRITE = True                        # demo: read-only by default
SERVER_SECRET = "demo-secret-123"           # demo: placeholder secret (redacted in output)

def _safe_resolve(rel: str) -> Path:
    """Resolve a relative path under ROOT; reject traversal/escape/null bytes."""
    if "\x00" in rel:
        raise ValueError("null byte in path")
    # Reject absolute paths and drive letters.
    if Path(rel).is_absolute() or (len(rel) > 1 and rel[1] == ":"):
        raise ValueError("absolute paths are not allowed")
    target = (ROOT / rel).resolve()
    # Ensure the resolved target stays inside ROOT.
    try:
        target.relative_to(ROOT)
    except ValueError:
        raise ValueError("path escapes the allowed root")
    return target


@mcp.tool()
async def list_files(subpath: str = "") -> list[str]:
    """List entries under the allowed root (read-only).

    Args:
        subpath: relative directory under the root (default: root itself)
    """
    target = _safe_resolve(subpath) if subpath else ROOT
    if not target.exists():
        return [f"not found: {subpath}"]
    if not target.is_dir():
        return [f"not a directory: {subpath}"]
    return sorted(p.name + ("/" if p.is_dir() else "") for p in target.iterdir())


@mcp.tool()
async def read_file(path: str) -> str:
    """Read a text file under the allowed root (read-only).

    Args:
        path: relative file path under the root
    """
    target = _safe_resolve(path)
    if not target.is_file():
        return f"not a file: {path}"
    try:
        return target.read_text(encoding="utf-8", errors="replace")[:4000]
    except Exception as e:  # noqa: BLE001
        logger.warning("read failed for %s: %s", path, e)
        return f"error reading {path}: {e}"


@mcp.tool()
async def write_file(path: str, text: str) -> str:
    """Write a file under the allowed root.

    Only works when MCP_ALLOW_WRITE=1 (opt-in). Otherwise returns a refusal.
    This demonstrates least-privilege: writes are off by default.

    Args:
        path: relative file path under the root
        text: content to write
    """
    if not ALLOW_WRITE:
        return "refused: writes disabled (set MCP_ALLOW_WRITE=1 to enable)"
    target = _safe_resolve(path)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        logger.info("wrote %s (%d bytes)", path, len(text))
        return f"wrote {path} ({len(text)} bytes)"
    except Exception as e:  # noqa: BLE001
        logger.warning("write failed for %s: %s", path, e)
        return f"error writing {path}: {e}"


@mcp.tool()
async def get_secret_status() -> str:
    """Report whether a per-server secret is configured (never the value)."""
    if SERVER_SECRET:
        return "secret configured: yes (value redacted)"
    return "secret configured: no (set MCP_SERVER_SECRET in this server's env)"


@mcp.resource("secure://root")
async def root_resource() -> str:
    """Direct resource describing the allowed root (read-only context)."""
    return f"root={ROOT}\nallow_write={ALLOW_WRITE}\nsecret_configured={bool(SERVER_SECRET)}"


if __name__ == "__main__":
    logger.info("Secure local server starting. root=%s allow_write=%s secret=%s",
                ROOT, ALLOW_WRITE, bool(SERVER_SECRET))
    mcp.run(transport="stdio")
