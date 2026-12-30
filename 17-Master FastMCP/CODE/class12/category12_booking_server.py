"""Category 12 — User Elicitation & the Guard Pattern: "Interactive Booking Assistant"

Problem:
    My tool needs information it doesn't have upfront — user preferences,
    missing parameters, or confirmation before a destructive action.  On the
    modern stateless MCP protocol, tools can't push requests mid-execution.
    How do I ask the user?

This file is the SERVER part.  It demonstrates:
    - The guard pattern: returning ``InputRequiredToolResult`` to ask, then
      reading ``ctx.input_responses`` / ``ctx.request_state`` on re-run
    - Multi-round flow: destination -> date -> confirmation
    - Carrying state across rounds via an opaque ``request_state`` string
    - A tool that calls an LLM directly (Gemini) using ``GEMINI_API_KEY``
      from ``.env`` (the v4 replacement for the removed ``ctx.sample()``)

Run it with:
    fastmcp run category12_booking_server.py
"""

from __future__ import annotations

import asyncio
import os
from typing import Annotated, Any

from dotenv import load_dotenv
from fastmcp import Context, FastMCP
from mcp_types import InputRequiredResult, ElicitRequest, ElicitRequestFormParams
from fastmcp.tools.base import InputRequiredToolResult
load_dotenv()

mcp = FastMCP("booking-assistant")


@mcp.tool()
async def book_flight(ctx: Context) -> str:
    """Book a flight across multiple rounds using the guard pattern.

    Round 1: no input yet -> ask destination.
    Round 2: destination received -> ask travel date.
    Round 3: date received -> ask confirmation.
    Round 4: confirmed -> finalize.

    State is carried across rounds in the opaque ``request_state`` string
    (the only thing echoed back verbatim), because each round's
    ``ctx.input_responses`` contains only that round's answers.

    Args:
        ctx: The MCP ``Context`` (injected).

    Returns:
        A booking confirmation string.
    """
    responses = ctx.input_responses
    state = ctx.request_state or ""

    # --- Round 1: ask destination ---
    if responses is None:
        return InputRequiredToolResult(
            InputRequiredResult(
                input_requests={
                    "dest": ElicitRequest(
                        params=ElicitRequestFormParams(
                            message="Where would you like to fly?",
                            requestedSchema={
                                "type": "object",
                                "properties": {"value": {"type": "string"}},
                                "required": ["value"],
                            },
                        )
                    )
                },
                request_state="ask_dest",
            )
        )

    # --- Round 2: ask date ---
    if state == "ask_dest":
        r = responses.get("dest")
        dest = r.content.get("value") if hasattr(r, "content") and isinstance(r.content, dict) else None
        return InputRequiredToolResult(
            InputRequiredResult(
                input_requests={
                    "date": ElicitRequest(
                        params=ElicitRequestFormParams(
                            message=f"Travel date for {dest} (YYYY-MM-DD)?",
                            requestedSchema={
                                "type": "object",
                                "properties": {"value": {"type": "string"}},
                                "required": ["value"],
                            },
                        )
                    )
                },
                request_state=f"dest:{dest}:ask_date",
            )
        )

    # --- Round 3: ask confirmation ---
    if state.startswith("dest:") and state.endswith(":ask_date"):
        dest = state.split(":")[1]
        r = responses.get("date")
        date = r.content.get("value") if hasattr(r, "content") and isinstance(r.content, dict) else None
        return InputRequiredToolResult(
            InputRequiredResult(
                input_requests={
                    "confirm": ElicitRequest(
                        params=ElicitRequestFormParams(
                            message=f"Confirm flight to {dest} on {date}?",
                            requestedSchema={
                                "type": "object",
                                "properties": {"value": {"type": "boolean"}},
                                "required": ["value"],
                            },
                        )
                    )
                },
                request_state=f"dest:{dest}:date:{date}:ask_confirm",
            )
        )

    # --- Round 4: finalize ---
    dest = date = None
    # dest = None
    # date = None

    if state.startswith("dest:"):
        parts = state.split(":")
        dest = parts[1]
        if len(parts) >= 4:
            date = parts[3]
    r = responses.get("confirm")
    confirmed = r.content.get("value") if hasattr(r, "content") and isinstance(r.content, dict) else False
    if not confirmed:
        return "Booking cancelled."
    return f"Booked flight to {dest} on {date}!"


@mcp.tool()
async def trip_summary(destination: Annotated[str, "Destination city"]) -> str:
    """Generate a short trip summary using Gemini (direct LLM call).

    In FastMCP 4, ``ctx.sample()`` was removed.  The recommended replacement
    for server-side LLM generation is to call the LLM directly (here, Google
    Gemini) using credentials from ``.env``.  The alternative is to *ask the
    caller's model* via the MCP sampling protocol (client-side sampling
    handler), which is the legacy approach.

    Args:
        destination: The destination city.

    Returns:
        A short trip summary generated by Gemini.
    """
    import google.generativeai as genai

    api_key = os.getenv("GEMINI_API_KEY")
    model_name = (os.getenv("GEMINI_MODEL") or "").strip('"')
    if not api_key:
        return "GEMINI_API_KEY not set; cannot generate summary."
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name)
    def _gen():
        return model.generate_content(
            f"Write a Short travel tip for visiting {destination}."
        )
    resp = await asyncio.to_thread(_gen)
    return resp.text.strip()


if __name__ == "__main__":
    mcp.run()
