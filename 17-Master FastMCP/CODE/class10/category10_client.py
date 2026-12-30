"""Category 10 — Middleware, Caching & Observability: Test Client

This is the CLIENT companion to ``category10_observability_server.py``.

Problem:
    I need cross-cutting behavior (logging, timing, rate limiting, caching,
    error handling) without touching every tool.

What this script does:
    1. Connects *in-memory* to the observability server.
    2. Calls ``slow_compute(5)`` twice — second call is cached (fast).
    3. Calls ``flaky_tool`` — succeeds after retries.
    4. Calls ``big_output`` — response is truncated by ResponseLimitingMiddleware.
    5. Calls ``fast_echo`` several times to exercise rate limiting.
    6. Reads the audit log collected by the custom AuditMiddleware.

Run it with:
    python category10_client.py
""" 

from __future__ import annotations

import asyncio
import os
import sys
import time

from fastmcp import Client

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from category10_observability_server import mcp


async def main() -> None:
    async with Client(mcp) as client:
        print("=== 1. Slow compute (first call, ~0.3s) ===")
        t0 = time.time()
        r = await client.call_tool("slow_compute", {"n": 5})
        print(f"  result={r.data} elapsed={time.time()-t0:.3f}s")

        print("\n=== 2. Slow compute (second call, cached) ===")
        t0 = time.time()
        r = await client.call_tool("slow_compute", {"n": 5})
        print(f"  result={r.data} elapsed={time.time()-t0:.3f}s")

        print("\n=== 3. Flaky tool (retries then succeeds) ===")
        r = await client.call_tool("flaky_tool", {})
        print(f"  result={r.data}")

        print("\n=== 4. Big output (response limiting) ===")
        r = await client.call_tool("big_output", {})
        text = r.content[0].text if r.content else ""
        print(f"  length={len(text)} (truncated)")

        print("\n=== 5. Audit log ===")
        r = await client.call_tool("audit_log", {})
        print(f"  entries={len(r.data)}")
        for e in r.data[:6]:
            print(f"    {e}")

        print("\n=== 6. Rate limiting (trigger the limit) ===")
        hits = 0
        for i in range(25):
            try:
                await client.call_tool("fast_echo", {"text": f"msg{i}"})
                hits += 1
            except Exception as e:
                print(f"  throttled after {hits} calls: {str(e)[:60]}")
                break
        print(f"  total successful before throttle: {hits}")


if __name__ == "__main__":
    asyncio.run(main())
