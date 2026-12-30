"""Category 7 — Versioning & API Evolution: "Versioned Calculator API"

Problem:
    I need to serve two different API versions (v1 and v2) from the same
    codebase.  Clients should automatically get the highest version, but
    some clients need to pin to v1.  How do I manage this?

This file is the SERVER part.  It demonstrates:
    - Registering multiple versions of the same tool (``calculate`` v1.0
      and v2.0)
    - A versioned resource and a versioned prompt
    - ``VersionFilter`` transforms to expose v1-only and v2-only surfaces
    - Version discovery via ``tool.meta.fastmcp.versions``

Run it with:
    fastmcp run category7_versioned_server.py
"""
from __future__ import annotations

"""
Calculator App
    |
    |-- Version 1.0.0
    |      Addition
    |      Subtraction
    |
    |-- Version 1.1.0
    |      Addition
    |      Subtraction
    |      Multiplication
    |
    |-- Version 1.2.0
           Addition
           Subtraction
           Multiplication
           Division

release -> new Version 1.2 with new functionlity

version = 0.0.0 
0 -> major Update 0 -> minor update 0 -> patch

1.0.0 -> 2.0.0 -> Major 
1.1.0 -> 1.2.0 -> Minor
1.2.2 -> 1.2.3 -> Patch

FastMCP -> 5.0.0

Version in MCP:-

MCP protocol Versioning -> 2026-07-28
MCP component Versioning -> calv.1.0 -> components Level Versioning


"""


from typing import Annotated, Any

from fastmcp import FastMCP
from fastmcp.server.transforms import VersionFilter

# ---------------------------------------------------------------------------
# Base server — holds BOTH versions of every component
# ---------------------------------------------------------------------------

base = FastMCP("calc-base")


@base.tool(version="1.0.0")
def calculate(a: Annotated[float, "First operand"], b: Annotated[float, "Second operand"]) -> float:
    """Add two numbers (v1.0).

    The v1.0 API takes exactly two operands and always adds them.

    Args:
        a: First operand.
        b: Second operand.

    Returns:
        The sum of a and b.
    """
    return a + b


@base.tool(version="2.0.0")
def calculate(
    a: Annotated[float, "First operand"],
    b: Annotated[float, "Second operand"],
    mode: Annotated[str, "Operation mode"] = "add",
) -> float:
    """Arithmetic with a mode selector (v2.0).

    v2.0 adds a ``mode`` argument supporting ``add`` and ``mul``.

    Args:
        a: First operand.
        b: Second operand.
        mode: ``add`` (default) or ``mul``.

    Returns:
        The result of the selected operation.
    """
    if mode == "mul":
        return a * b
    return a + b


@base.resource("config://calc", version="1.0")
def calc_config_v1() -> dict[str, Any]:
    """v1.0 configuration (minimal)."""
    return {"api": "v1", "features": ["add"]}


@base.resource("config://calc", version="2.0")
def calc_config_v2() -> dict[str, Any]:
    """v2.0 configuration (extended)."""
    return {"api": "v2", "features": ["add", "mul", "mode"]}


@base.prompt(version="1.0")
def calc_prompt(x: Annotated[float, "Value"]) -> str:
    """v1.0 prompt template."""
    return f"Compute the sum involving {x}."


@base.prompt(version="2.0")
def calc_prompt(x: Annotated[float, "Value"], mode: Annotated[str, "Mode"] = "add") -> str:
    """v2.0 prompt template."""
    return f"Compute ({mode}) involving {x}."

# ---------------------------------------------------------------------------
# Version-filtered surfaces
# ---------------------------------------------------------------------------

# v1-only: expose only versions < 2.0 (plus unversioned).
v1_only = FastMCP("calc-v1-only")
v1_only.mount(base, namespace="")
v1_only.add_transform(VersionFilter(version_lt="2.0"))

# v2-only: expose only versions >= 2.0.
v2_only = FastMCP("calc-v2-only")
v2_only.mount(base, namespace="")
v2_only.add_transform(VersionFilter(version_gte="2.0"))

# The default `mcp` is the full multi-version server.
mcp = base

if __name__ == "__main__":
    mcp.run()
