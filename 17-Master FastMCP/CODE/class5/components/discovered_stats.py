"""Components discovered automatically by FileSystemProvider.

This file is NOT imported by the orchestrator directly.  Instead,
``FileSystemProvider`` scans the ``components/`` folder, imports each
Python module, and extracts any object decorated with the standalone
``@tool`` / ``@resource`` / ``@prompt`` decorators.

Why this matters: you can drop a new ``.py`` file into the folder and the
server picks it up on reload — no edits to the orchestrator required.
"""

from fastmcp.resources.function_resource import resource
from fastmcp.tools.function_tool import tool


@tool
def discovered_stats(values: list[float]) -> dict:
    """Compute basic statistics over a list of numbers.

    This tool was discovered from the filesystem by ``FileSystemProvider``,
    not registered with ``@mcp.tool``.  It demonstrates auto-discovery.

    Args:
        values: The numbers to analyse.

    Returns:
        A dict with count, sum, min, max, and mean.
    """
    if not values:
        return {"count": 0}
    return {
        "count": len(values),
        "sum": sum(values),
        "min": min(values),
        "max": max(values),
        "mean": sum(values) / len(values),
    }


@resource("discovered://version")
def discovered_version() -> str:
    """Return the version of the discovered-components module.

    A static resource auto-discovered from the filesystem.
    """
    return "1.0.0"
