"""Category 5 — Server Composition: Providers & Mounting: "Orchestrator Server"

What Is Server Composition, proxy, Providers, Mounting & Orchestrator Server In MCP
Problem:
    My system has many focused servers (weather, calendar, database).  How
    do I combine them into one server that clients connect to — and how do I
    source components from databases, files, or other MCP servers?

This file is the SERVER part.  It demonstrates:
    - A child server (weather) mounted with a namespace
    - A second server (database) wrapped with ``create_proxy`` and mounted
    - ``FileSystemProvider`` discovering components from a folder
    - ``SkillsDirectoryProvider`` serving an agent skill as a resource
    - The main server composing all of the above

Run it with:
    fastmcp run category5_orchestrator_server.py
"""
from __future__ import annotations

"""
Weather -> weather -> weather_get_weather()

flow-
client -> weather = weather -> server!


db_proxy = create_proxy(db_server)
client -> database -> proxy -> database
"""

"""
project/
├── main.py
└── components/
    ├── math_tools.py
    └── text_tools.py
    
"""


from pathlib import Path
from typing import Annotated, Any

from fastmcp import FastMCP
from fastmcp.server.providers import FileSystemProvider, SkillsDirectoryProvider
from fastmcp.server.server import create_proxy

# ---------------------------------------------------------------------------
# Child server 1 — Weather
# ---------------------------------------------------------------------------

weather_server = FastMCP("weather-server")

@weather_server.tool()
def get_weather(city: Annotated[str, "City name"]) -> dict[str, Any]:
    """Return (simulated) weather for *city*.

    This tool lives on a *separate* FastMCP server that will be mounted
    into the orchestrator under the ``weather`` namespace, becoming
    ``weather_get_weather``.

    Args:
        city: The city to look up.

    Returns:
        A dict with temperature, condition, and humidity.
    """
    data = {
        "london": {"temp_c": 12, "condition": "cloudy", "humidity": 78},
        "paris": {"temp_c": 18, "condition": "sunny", "humidity": 45},
        "tokyo": {"temp_c": 22, "condition": "rainy", "humidity": 88},
    }
    return data.get(city.lower(), {"temp_c": None, "condition": "unknown", "humidity": None})


@weather_server.resource("weather://cities")
def weather_cities() -> list[str]:
    """List the cities the weather server knows about.

    Resources on a mounted server become available under the mount namespace.
    """
    return ["london", "paris", "tokyo"]


# ---------------------------------------------------------------------------
# Child server 2 — Database (will be proxied, not mounted directly)
# ---------------------------------------------------------------------------


db_server = FastMCP("db-server")

@db_server.tool()
def query(sql: Annotated[str, "SQL query to run"]) -> str:
    """Run a (simulated) SQL query against the database.

    Args:
        sql: The SQL statement.

    Returns:
        A fake result string.
    """
    return f"result rows for: {sql}"


# Wrap the db server in a proxy so the orchestrator talks to it through the
# proxy layer (mirrors how you'd front a remote MCP server).
db_proxy = create_proxy(db_server)

# ---------------------------------------------------------------------------
# Orchestrator — composes everything
# ---------------------------------------------------------------------------

HERE = Path(__file__).resolve().parent

mcp = FastMCP("orchestrator-server")

# 1. Mount the weather server under the "weather" namespace.
mcp.mount(weather_server, namespace="weather")

# 2. Mount the proxied database server under the "db" namespace.
mcp.mount(db_proxy, namespace="db")

# 3. Discover components from the components/ folder.
mcp.add_provider(FileSystemProvider(HERE / "components"))

# 4. Serve the weather-summary skill.
mcp.add_provider(SkillsDirectoryProvider(HERE / "skills"))


@mcp.tool()
def orchestrator_status() -> dict[str, Any]:
    """Report which providers are wired into the orchestrator.

    A simple introspection tool so clients can verify composition.

    Returns:
        A dict listing the mounted namespaces and discovered providers.
    """
    return {
        "mounted": ["weather", "db"],
        "discovered_from": "components/",
        "skills_from": "skills/",
    }


if __name__ == "__main__":
    mcp.run()
