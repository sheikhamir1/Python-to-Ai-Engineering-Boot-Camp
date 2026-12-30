"""Category 18 — AI SDK & Agent Integration: Gemini Agent with MCP Tools

Problem:
    I want to connect my FastMCP server to GPT, Claude, Gemini, or a
    Pydantic AI agent.  I also want to install my server into Claude
    Desktop, Cursor, or the Gemini CLI.  How do I bridge FastMCP with the
    AI ecosystem?

This file is the AGENT part.  It builds a Pydantic AI agent (Gemini) that
connects to the weather and notes FastMCP servers via MCPToolset and can
call their tools in conversation.

python -m pip install pydantic-ai python-dotenv

Install into clients (manual, run from a server file's folder):

npm install -g @google/gemini-cli
gemini (Add Auth)
fastmcp install gemini-cli category18_weather_server.py
gemini (to Run Agent)


Run it with:
    python category18_agent.py
"""

from __future__ import annotations

import asyncio
import os
import sys

from dotenv import load_dotenv

load_dotenv()
os.environ.setdefault("GOOGLE_API_KEY", os.getenv("GEMINI_API_KEY", ""))

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from category18_notes_server import mcp as notes_server
from category18_weather_server import mcp as weather_server

from pydantic_ai import Agent
from pydantic_ai.mcp import MCPToolset

model_name = (os.getenv("GEMINI_MODEL") or "").strip('"')

agent = Agent(
    f"google:{model_name}",
    instructions=(
        "You are a helpful assistant with access to weather and notes tools. "
        "Use them when relevant to answer the user's request."
    ),
    toolsets=[MCPToolset(weather_server), MCPToolset(notes_server)],
)


async def main() -> None:
    """Run a sample conversation exercising both servers."""
    prompt = "What's the weather in Mumbai and Delhi? Then add a note 'checked weather' and list all notes."
    result = await agent.run(prompt)
    print("=== Agent output ===")
    print(result.output)


if __name__ == "__main__":
    asyncio.run(main())
