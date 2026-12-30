"""Category 12 — User Elicitation & the Guard Pattern: Test Client

This is the CLIENT companion to ``category12_booking_server.py``.

Problem:
    My tool needs information it doesn't have upfront.  On the modern
    stateless protocol, tools can't push requests mid-execution.

What this script does:
    1. Connects *in-memory* with an elicitation handler.
    2. Calls ``book_flight`` — the guard pattern drives 3 elicitation
       rounds (destination -> date -> confirmation) and returns a booking.
    3. Calls ``trip_summary("Paris")`` — server calls Gemini directly.

Run it with:
    python category12_client.py
"""

from __future__ import annotations

import asyncio
import os
import sys

from fastmcp import Client

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from category12_booking_server import mcp


async def elicitation_handler(message, response_type, params, ctx):
    print(f"  [client] elicitation: {message}")
    if "Where would" in message:
        return {"value": "Mumbai"}
    if "Travel date" in message:
        return {"value": "2025-06-15"}
    if "Confirm" in message:
        return {"value": True}
    return {"value": None}


async def main() -> None:
    async with Client(mcp, elicitation_handler=elicitation_handler) as client:
        print("=== 1. book_flight (guard pattern, 3 rounds) ===")
        r = await client.call_tool("book_flight", {})
        print(f"  result: {r.data}")

        print("\n=== 2. trip_summary (Gemini direct call) ===")
        r = await client.call_tool("trip_summary", {"destination": "Delhi"})
        print(f"  {r.data}")


if __name__ == "__main__":
    asyncio.run(main())
