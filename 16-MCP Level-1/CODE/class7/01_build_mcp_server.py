"""
Phase 3.1 — Build an MCP Server (Python)
============================================================
Protocol version: 2026-07-28

THEORY (from official docs)
---------------------------
MCP servers can provide THREE main capabilities:
  1. Resources — file-like data that can be read by clients (API responses, file contents).
  2. Tools      — functions that can be called by the LLM (with user approval).
  3. Prompts    — pre-written templates that help users accomplish specific tasks.

This tutorial focuses on TOOLS.

LOGGING RULES (critical for stdio servers):
  - For STDIO-based servers: NEVER write to stdout. stdout is the JSON-RPC channel;
    any print() corrupts messages and breaks the server.
  - For HTTP-based servers: stdout logging is fine.
  - Best practice: use the standard library `logging` module (writes to stderr),
    create one logger per module with logging.getLogger(__name__).

PREREQUISITES:
  - Python 3.10+
  - Python MCP SDK 2.0.0+ (pip/uv: "mcp[cli]")
  - Familiarity with Python and LLMs.

ENVIRONMENT (shared, at repo root):
  A single .venv lives at D:\\Youtube\\Python\\17-MCP\\Learning\\.venv and is used
  by EVERY phase. Activate it before running any script:
      .venv\\Scripts\\activate
  Install once (from repo root):
      uv pip install "mcp[cli]" google-genai
  Do NOT create per-phase venvs. Put GEMINI_API_KEY in a root .env file.

WHAT WE BUILD:
  A weather server exposing two tools:
    - get_alerts(state)        -> active weather alerts for a US state
    - get_forecast(lat, lon)   -> 5-period forecast for a location
  Data comes from the US National Weather Service API (api.weather.gov).

NOTE ON LLM PROVIDER:
  The server is LLM-agnostic. It exposes tools; whichever host/LLM (Claude, Gemini, ...)
  connects will discover and call them. The choice of Gemini 3.1 Flash Lite only matters
  in the CLIENT (Phase 3.2), not here.

CONFIGURATION (Claude Desktop / any MCP host):
  claude_desktop_config.json (or .vscode/mcp.json):
  {
    "mcpServers": {
      "weather": {
        "command": "D:\\\\Youtube\\\\Python\\\\17-MCP\\\\Learning\\\\.venv\\\\Scripts\\\\python.exe",
        "args": ["D:\\\\Youtube\\\\Python\\\\17-MCP\\\\Learning\\\\Phase 3\\\\01_build_mcp_server.py"]
      }
    }
  }
  Restart the host after editing. Paths MUST be absolute.

SETUP (correct order, shared root .venv, Windows PowerShell)
-----------------------------------------------------------
WHY: One shared .venv at repo root holds mcp + google-genai for ALL phases.
     The server speaks JSON-RPC over stdio; an MCP host or the Inspector
     drives it. NEVER print() in this process (corrupts the channel).

Step 1 — Install uv (once, if not already).
  Command:
      powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  Then restart the terminal and verify:
      uv --version

Step 2 — Create the SHARED virtual environment at repo root (run from
        D:\\Youtube\\Python\\17-MCP\\Learning).
  Command:
      uv venv .venv --python 3.12
  Result: .venv\\ created at repo root.

Step 3 — Activate it.
  Command:
      .venv\\Scripts\\activate

Step 4 — Install dependencies once (mcp brings httpx; google-genai for client).
  Command:
      uv pip install "mcp[cli]" google-genai

Step 5 — (Optional) Put your Gemini key in a root .env file:
      GEMINI_API_KEY=your-key-here
  The client loads it via python-dotenv.

Step 6 — Run the server (stdio). It blocks waiting for JSON-RPC on stdin.
  Command (from repo root):
      .venv\\Scripts\\python "Phase 3\\01_build_mcp_server.py"
  Expected: no stdout (logs go to stderr). Process stays alive.

Step 7 — Test with the MCP Inspector (SECOND terminal, repo root).
  Command:
      npx @modelcontextprotocol/inspector --cli .venv\\Scripts\\python "Phase 3\\01_build_mcp_server.py" --protocol-era modern --method tools/list
  Why: verifies the server answers 2026-07-28 clients and lists get_alerts/get_forecast.
  Note: Inspector defaults to "legacy" era; run once more with --protocol-era legacy
  to confirm backward compatibility.

Step 8 — Run the Gemini client (it spawns the server itself; do NOT start Step 6).
  Command (from repo root):
      .venv\\Scripts\\python "Phase 3\\02_build_mcp_client.py" "Phase 3\\01_build_mcp_server.py"
  Then type a query at "Query:" and press Enter; type "quit" to exit.

HOST CONFIG (optional, to use inside Claude Desktop / any MCP host):
  {
    "mcpServers": {
      "weather": {
        "command": "D:\\\\Youtube\\\\Python\\\\17-MCP\\\\Learning\\\\.venv\\\\Scripts\\\\python.exe",
        "args": ["D:\\\\Youtube\\\\Python\\\\17-MCP\\\\Learning\\\\Phase 3\\\\01_build_mcp_server.py"]
      }
    }
  }
  Restart the host after editing. Paths MUST be absolute.

RULES TO REMEMBER:
  - Python 3.10+ required.
  - NEVER print() in a stdio server (corrupts JSON-RPC). Use logging (stderr).
  - Server is LLM-agnostic; the host/LLM (Claude, Gemini, ...) drives it.
  - Do NOT create per-phase venvs; use the shared root .venv.
"""

import logging
from typing import Any

import httpx  # HTTP client the MCP SDK itself depends on; `mcp[cli]` brings it in
from mcp.server import MCPServer

# ---------------------------------------------------------------------------
# Module-level logger -> writes to stderr (safe for stdio transport).
# ---------------------------------------------------------------------------
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Server instance
# ---------------------------------------------------------------------------
mcp = MCPServer("weather")

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
NWS_API_BASE = "https://api.weather.gov"
USER_AGENT = "weather-app/1.0"


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
async def make_nws_request(url: str) -> dict[str, Any] | None:
    """Make a request to the NWS API with proper error handling.

    Returns parsed JSON or None on failure. Logs to stderr only.
    """
    headers = {"User-Agent": USER_AGENT, "Accept": "application/geo+json"}
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers, timeout=30.0)
            response.raise_for_status()
            logger.info("main response", response)
            return response.json()
        except Exception as exc:  # noqa: BLE001 - intentional broad catch for demo
            logger.warning("NWS request failed for %s: %s", url, exc)
            return None


def format_alert(feature: dict) -> str:
    """Format an alert feature into a readable string."""
    props = feature["properties"]
    logger.info("props",props)
    return (
        f"Event: {props.get('event', 'Unknown')}\n"
        f"Area: {props.get('areaDesc', 'Unknown')}\n"
        f"Severity: {props.get('severity', 'Unknown')}\n"
        f"Description: {props.get('description', 'No description available')}\n"
        f"Instructions: {props.get('instruction', 'No specific instructions provided')}"
    )


# ---------------------------------------------------------------------------
# Tool implementations
#   The MCPServer class uses Python type hints + docstrings to auto-generate
#   tool definitions (name, description, inputSchema). So the docstring and
#   type hints ARE the schema.
# ---------------------------------------------------------------------------
@mcp.tool()
async def get_alerts(state: str) -> str:
    """Get weather alerts for a US state.

    Args:
        state: Two-letter US state code (e.g. CA, NY)
    """
    logger.info("get_alerts called for state=%s", state)
    url = f"{NWS_API_BASE}/alerts/active/area/{state}"
    data = await make_nws_request(url)

    if not data or "features" not in data:
        return "Unable to fetch alerts or no alerts found."

    if not data["features"]:
        return "No active alerts for this state."

    alerts = [format_alert(feature) for feature in data["features"]]
    return "\n---\n".join(alerts)


@mcp.tool()
async def get_forecast(latitude: float, longitude: float) -> str:
    """Get weather forecast for a location.

    Args:
        latitude: Latitude of the location
        longitude: Longitude of the location
    """
    logger.info("get_forecast called for lat=%s lon=%s", latitude, longitude)

    # First get the forecast grid endpoint
    points_url = f"{NWS_API_BASE}/points/{latitude},{longitude}"
    points_data = await make_nws_request(points_url)

    if not points_data:
        return "Unable to fetch forecast data for this location."

    # Get the forecast URL from the points response
    forecast_url = points_data["properties"]["forecast"]
    forecast_data = await make_nws_request(forecast_url)

    if not forecast_data:
        return "Unable to fetch detailed forecast."

    # Format the periods into a readable forecast
    periods = forecast_data["properties"]["periods"]
    forecasts = []
    for period in periods[:5]:  # Only show next 5 periods
        forecast = (
            f"{period['name']}:\n"
            f"Temperature: {period['temperature']}°{period['temperatureUnit']}\n"
            f"Wind: {period['windSpeed']} {period['windDirection']}\n"
            f"Forecast: {period['detailedForecast']}"
        )
        forecasts.append(forecast)

    return "\n---\n".join(forecasts)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # transport="stdio" -> speaks JSON-RPC over stdin/stdout.
    # NEVER print() in this process; use logger (stderr) instead.
    logger.info("Weather MCP server starting on stdio (waiting for host messages)...")
    mcp.run(transport="stdio")


# ---------------------------------------------------------------------------
# THEORY RECAP (visual)
# ---------------------------------------------------------------------------
#   Host  --(stdio)-->  Server process
#     |                      |
#     |  tools/list          |  -> returns get_alerts, get_forecast + schemas
#     |  tools/call          |  -> executes function, returns content[]
#     |                      |
#   Approval gate lives in the HOST, not the server.
#
# VISUAL FLOW:
#   User -> Host LLM -> "call get_forecast(lat,lon)" -> MCP client
#        -> server (stdio) -> NWS API -> result -> client -> LLM -> User
