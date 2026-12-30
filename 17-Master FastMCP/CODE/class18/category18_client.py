"""Category 18 — AI SDK & Agent Integration: Test Client

This is the CLIENT companion.  It runs the Pydantic AI agent defined in
``category18_agent.py`` and verifies it can call tools on both MCP servers.

Run it with:
    python category18_client.py
"""

from __future__ import annotations

import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from category18_agent import agent, main

if __name__ == "__main__":
    asyncio.run(main())
