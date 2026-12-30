r"""
Phase 4 (Practical Lab) — Client exercising spec features
=========================================================
Protocol version: 2026-07-28

THEORY (from official spec, Phase 4)
-----------------------------------
This lab client demonstrates BASE-PROTOCOL spec features in working code.

1. STATELESSNESS / _meta
   The SDK stamps protocolVersion + clientCapabilities on every request
   automatically. server_info comes back in result _meta (printed below).
   Example: print(client.protocol_version), tools.meta.

2. server/discover
   SDK negotiates the version on connect (modern vs legacy). Prints
   server_info and protocol_version.

3. tools/list caching hints
   Each list result carries resultType, ttlMs, cacheScope. SDK exposes
   result_type and meta. Clients should treat a cached list as stale once a
   list_changed notification arrives, even before TTL expires.

4. PROGRESS
   Pass progress_callback to call_tool; SDK invokes it on
   notifications/progress. Signature: async (progress, total, message).

5. SUBSCRIBE AND NOTIFY
   client.listen(tools_list_changed=True) opens a subscriptions/listen stream.
   Server pushes notifications/tools/list_changed (tagged with subscriptionId).
   Client receives the event and refreshes tools/list. Stream state is scoped
   to the request; re-listen on channel drop.

6. MRTR (Multi Round-Trip Requests)
   When a server needs client input (sampling/elicitation/roots), it returns
   resultType='input_required' with inputRequests; the client retries with
   input_responses + request_state. The SDK drives this via the elicitation_callback;
   see on_elicit below. confirm_action returns the final result after acceptance.

WHAT WE BUILD
-------------
A client that connects to 01_protocol_lab_server.py and exercises:
  - tools/list (with meta/caching hints)
  - confirm_action (MRTR via InputRequiredResult + ElicitResult)
  - slow_compute (progress callback)
  - add_tool + live tools/list_changed subscription (notification + refresh)

RUN (from repo root, shared .venv):
  .venv\Scripts\python "Phase 4\02_protocol_lab_client.py" "Phase 4\01_protocol_lab_server.py"

RULES TO REMEMBER:
  - Python 3.10+; shared root .venv; no per-phase venvs.
  - progress_callback signature: async (progress, total, message).
  - Subscriptions are best-effort; re-listen + refetch on drop.
  - Do not rely on connection identity for state (stateless protocol).
"""

import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import TextContent, CallToolResult, ElicitResult

sys.path.insert(0, str(Path(__file__).resolve().parents[1])) 

def server_params(path: str) -> StdioServerParameters:
    return StdioServerParameters(command=sys.executable, args=[path])


async def on_progress(progress: float, total: float | None, message: str | None) -> None:
    print(f"    [progress] {progress}/{total} {message or ''}")

async def on_elicit(context, params) -> ElicitResult:
    print(f"    [elicitation] server asks: {getattr(params, 'message', params)}")
    # Auto-confirm for the lab demo.
    return ElicitResult(action="accept", content={"confirm": True})


async def demo_confirm_action(client: Client) -> None:
    print("\n== confirm_action demo ==")
    res = await client.call_tool("confirm_action", {"action": "delete temp files"})
    print("  result:", [b.text for b in res.content if isinstance(b, TextContent)])


async def demo_progress(client: Client) -> None:
    print("\n== Progress demo (slow_compute 3s) ==")
    res = await client.call_tool("slow_compute", {"seconds": 10}, progress_callback=on_progress)
    print("  result:", [b.text for b in res.content if isinstance(b, TextContent)])


async def demo_subscriptions(client: Client) -> None:
    print("\n== Subscription demo (tools/list_changed) ==")
    async with client.listen(tools_list_changed=True) as sub:
        print("  honored filter:", sub.honored)
        # Trigger a change.
        await client.call_tool("add_tool", {"name": "new_dynamic_tool"})
        # Wait for the notification.
        try:
            event = await asyncio.wait_for(sub.__anext__(), timeout=5)
            print("  received event:", type(event).__name__, getattr(event, "method", event))
        except asyncio.TimeoutError:
            print("  (no notification received within 5s)")
        tools = await client.list_tools()
        print("  tools now:", [t.name for t in tools.tools])


async def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python 02_protocol_lab_client.py <server_script>")
        sys.exit(1)

    async with Client(stdio_client(server_params(sys.argv[1])), elicitation_callback=on_elicit) as client:
        info = client.server_info
        print("Connected. server_info:", info.name if info else None, info.version if info else None)
        print("protocol_version:", client.protocol_version)

        tools = await client.list_tools()
        print("\n== tools/list ==")
        print("  tools:", [t.name for t in tools.tools])
        # caching hints may be in meta or result; print whatever is available
        print("  meta:", getattr(tools, "meta", None))

        await demo_confirm_action(client)
        await demo_progress(client)
        await demo_subscriptions(client)

        print("\nDone.")


if __name__ == "__main__":
    asyncio.run(main())
