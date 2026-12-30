from __future__ import annotations
"""Category 2 — The Three Core Components: Tools, Resources, Prompts

Problem:
    What are tools, resources, and prompts — the three pillar types in MCP —
    and how do I define each one in FastMCP?

This file is the SERVER part. It defines a "Personal Dashboard Server" that
exposes:
    - Tools: a calculator (multiple return types + error handling + annotations)
    - Resources: config (static), system info (template), per-key lookups
    - Prompts: an analysis-request prompt with multi-message support

Run it with:
    fastmcp run category2_dashboard_server.py
"""


from dataclasses import dataclass
from enum import Enum
from typing import Annotated, Any

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.prompts import Message

mcp = FastMCP("dashboard-server")


class Op(str, Enum):
    """Supported arithmetic operations."""

    ADD = "add"
    SUB = "sub"
    MUL = "mul"
    DIV = "div"


@dataclass
class CalculationResult:
    """A structured result returned from the calculator tool."""

    expression: str
    result: float
    operation: str


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
def calculate(
    a: Annotated[float, "First operand"],
    b: Annotated[float, "Second operand"],
    op: Annotated[Op, "Operation to perform"] = Op.ADD,
) -> CalculationResult:
    """Perform a simple arithmetic calculation.

    The return type is a **dataclass**, which FastMCP auto-serialises to a
    structured JSON object.  This demonstrates how tools can return rich,
    typed payloads rather than just plain strings.

    Args:
        a: First operand.
        b: Second operand.
        op: Operation to perform (add, sub, mul, div).

    Returns:
        A ``CalculationResult`` dataclass with the expression, result, and
        operation name.

    Raises:
        ToolError: When division by zero is attempted.
    """
    if op == Op.DIV and b == 0:
        raise ToolError("Cannot divide by zero.")

    ops = {
        Op.ADD: a + b,
        Op.SUB: a - b,
        Op.MUL: a * b,
        Op.DIV: a / b,
    }
    value = ops[op]
    expr = f"{a} {op.value} {b}"
    return CalculationResult(expression=expr, result=value, operation=op.value)


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True})
def risky_divide(
    numerator: float,
    denominator: float,
    timeout: int = 30,
) -> float:
    """Divide with an explicit timeout annotation.

    The ``timeout`` parameter documents how long the tool is expected to
    take.  FastMCP uses this to set expectations for the client.

    Args:
        numerator: The number to divide.
        denominator: The number to divide by.
        timeout: Expected maximum execution time in seconds.

    Returns:
        The quotient.
    """
    return numerator / denominator


# ------------------------------------------------------------------
# Resources
# ------------------------------------------------------------------

@mcp.resource("config://app")
def app_config() -> dict[str, Any]:
    """Return the application configuration as a dictionary.

    Static resources have a fixed URI.  The return value here is a plain
    ``dict`` which FastMCP serialises as JSON.
    """
    return {
        "name": "Dashboard Server",
        "version": "1.0.0",
        "features": ["calculator", "system-info", "analysis-prompt"],
    }


SYSTEM_INFO: dict[str, str] = {
    "platform": "linux",
    "python_version": "3.12",
    "uptime_hours": "48",
    "cpu_cores": "8",
    "memory_gb": "32",
}


@mcp.resource("system://{key}")
def system_info(key: Annotated[str, "The system property to look up"]) -> str:
    """Return a single system property by key.

    This is a **resource template** — ``{key}`` is a path parameter that
    gets substituted into the URI.  When a client reads ``system://platform``,
    the value ``"platform"`` is passed as ``key``.
    """
    if key not in SYSTEM_INFO:
        return f"Unknown key: {key}"
    return SYSTEM_INFO[key]


@mcp.resource("system://")
def system_index() -> dict[str, str]:
    """List all available system-info keys.

    A static resource that serves as an index into the ``system://{key}``
    template, so clients know which keys are valid.
    """
    return {"keys": list(SYSTEM_INFO.keys())}


# ------------------------------------------------------------------
# Prompts
# ------------------------------------------------------------------

@mcp.prompt()
def analysis_request(
    topic: Annotated[str, "The topic to analyse"],
    depth: Annotated[int, "Analysis depth: 1 (shallow) to 5 (deep)"] = 3,
) -> list[tuple[str, str]]:
    """Generate a prompt that asks the LLM to produce an analysis report.

    Returns a list of ``(role, content)`` tuples — this maps to MCP's
    multi-message prompt format (``Message`` list).  Each tuple becomes a
    message with ``role`` set to the first element and ``content`` to the
    second.
    """
    return [
        Message(
            f"You are an expert analyst. Produce a structured analysis "
            f"report on: {topic}. Use depth level {depth} on a 1-5 scale.",
            role="user",
        ),
        Message(
            f"Analyse '{topic}' at depth {depth}. Include: key insights, "
            "data points, and actionable recommendations.",
            role="user",
        ),
    ]


if __name__ == "__main__":
    mcp.run()
