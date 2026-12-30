from __future__ import annotations

"""Category 1 - Getting Started & Installation: "Hello MCP: The Echo Server"

This is the first mini-project in the FastMCP 4.0.5 problem-based learning roadmap.

Problem:
    I've never used MCP before. How do I install FastMCP, launch a server,
    connect a client, and verify it works end-to-end?

This file is the SERVER part. It defines:
    - A single tool  : `echo`   -> echoes back the caller's text.
    - A single resource: `greeting://{name}` -> returns a personalised greeting.

Run it with:
    fastmcp run category1_echo_server.py
"""
"""
from __future__ import annotations

class User:
    def get_user(self) -> User:
        return self

NameError: name "User" is not defined

# -------------------------------------

Circular references/Imports
from __future__ import annotations

class User:
    def get_Order(self) -> list[Order]:
        return []

class Order:
    def get_user(self) -> User:
    return User()

"""

from fastmcp import FastMCP

mcp = FastMCP("echo-server")

@mcp.tool()
def echo(text: str) -> str:
    """Repeat back exactly what the caller said.

    Args:
        text: The message to echo.

    Returns:
        The same string, prefixed with "Echo:" to prove the round-trip.
    """
    return f"Echo: {text}"

@mcp.resource("greeting://{name}")
def greeting(name: str) -> str:
    """Return a friendly greeting for *name*.

    This is a *resource template* — the ``{name}`` segment in the URI
    is captured as a query parameter and passed to the function.

    Args:
        name: The name of the person to greet (from the URI path).

    Returns:
        A greeting string.
    """
    return f"Hello, {name}! Welcome to the FastMCP echo server."

@mcp.resource("config://app")
def get_config() -> str:
    return "Application configuration"

if __name__ == "__main__":
    mcp.run()
