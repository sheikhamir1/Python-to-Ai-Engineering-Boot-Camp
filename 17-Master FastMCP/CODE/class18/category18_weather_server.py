"""Category 18 — AI SDK & Agent Integration: Weather Server

Problem:
    I want to connect my FastMCP server to GPT, Claude, Gemini, or a
    Pydantic AI agent.  How do I bridge FastMCP with the AI ecosystem?

This file is a SERVER part (weather).  It exposes weather tools that a
Pydantic AI agent will call.

Run it with:
    fastmcp run category18_weather_server.py
"""

from __future__ import annotations
from typing import Annotated, Any
from fastmcp import FastMCP

mcp = FastMCP("weather-server")

WEATHER: dict[str, dict[str, Any]] = {
    "mumbai": {"temp_c": 32, "condition": "humid", "humidity": 78},
    "delhi": {"temp_c": 38, "condition": "sunny", "humidity": 30},
    "bangalore": {"temp_c": 26, "condition": "cloudy", "humidity": 60},
    "chennai": {"temp_c": 34, "condition": "rainy", "humidity": 85},
}


@mcp.tool()
def get_weather(city: Annotated[str, "City name"]) -> dict[str, Any]:
    """Return current weather for *city*.

    Args:
        city: The city to look up.

    Returns:
        A dict with temperature, condition, and humidity.
    """
    return WEATHER.get(city.lower(), {"temp_c": None, "condition": "unknown", "humidity": None})


@mcp.tool()
def list_cities() -> list[str]:
    """List all cities with weather data."""
    return list(WEATHER.keys())


if __name__ == "__main__":
    mcp.run()
