"""Category 11 — Background Tasks & Asynchronous Execution: Test Client

This is the CLIENT companion to ``category11_batch_server.py``.

Problem:
    My tool takes minutes to run.  Clients should start the task, poll for
    status, and get the result when done.

What this script does:
    1. Connects *in-memory* to the batch server.
    2. Calls ``process_batch(5)`` with a progress handler — verifies the
       client transparently runs it as a task and reports progress.
    3. Calls ``required_task(7)`` — a task-required tool.
    4. Calls ``worker_info``.

Run it with:
    python category11_client.py
"""

from __future__ import annotations

import asyncio
import os
import sys

from fastmcp import Client

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from category11_batch_server import mcp


async def main() -> None:
    progress_events = []

    async def progress_cb(progress, total, message):
        progress_events.append((progress, total, message))
        print(f"  [progress] {progress}/{total} — {message}")

    async with Client(mcp, progress_handler=progress_cb) as client:
        print("=== 1. process_batch(5) as a task ===")
        r = await client.call_tool("process_batch", {"items": 5})
        print(f"  result: {r.data}")
        print(f"  progress events: {len(progress_events)}")

        print("\n=== 2. required_task(7) (task-required) ===")
        r = await client.call_tool("required_task", {"n": 7})
        print(f"  result: {r.data}")

        print("\n=== 3. worker_info ===")
        r = await client.call_tool("worker_info", {})
        print(f"  {r.data}")


if __name__ == "__main__":
    asyncio.run(main())
