r"""
Phase 6.2 — Tasks Extension Client (Python)
==========================================
Protocol version: 2026-07-28

THEORY (from tasks overview)
---------------------------
MCP Tasks: server returns a durable handle (taskId) instead of blocking.
Client polls tasks/get for status (working/input_required/completed/failed/
cancelled) and fetches the final result via tasks/result. Task IDs survive
disconnects (crash resilience).

This client:
  1. Declares tasks support via ClientExtension (io.modelcontextprotocol/tasks).
  2. Calls start_job(duration) -> receives CreateTaskResult (resultType="task").
  3. Polls tasks/get until terminal status.
  4. Calls tasks/result to fetch the final output.

WHAT WE BUILD
-------------
A client that drives the Tasks server end-to-end.

RUN (from repo root, shared .venv):
  .venv\Scripts\python "Phase 8\02_tasks_client.py" "Phase 8\01_tasks_server.py"

RULES TO REMEMBER:
  - Python 3.10+; shared root .venv.
  - Client must declare the tasks extension in capabilities (extensions param).
  - Poll respecting poll_interval; stop at terminal status.
  - Task IDs should be persisted for crash resilience.
"""

import asyncio
import os
import sys
import time

from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.extension import ClientExtension
from mcp.types import CreateTaskResult


class TasksClientExt(ClientExtension):
    identifier = "io.modelcontextprotocol/tasks"

    def settings(self) -> dict:
        return {}


def server_params(path: str) -> StdioServerParameters:
    return StdioServerParameters(command=sys.executable, args=[path])


async def main() -> None:
    async with Client(stdio_client(server_params(sys.argv[1])), extensions=[TasksClientExt()]) as client:
        tools = await client.list_tools()
        print("Connected. tools:", [t.name for t in tools.tools])

        # Start a long-running job -> returns a task handle.
        res = await client.call_tool("start_job", {"duration": 7})
        print("start_job result_type:", res.result_type if hasattr(res, "result_type") else "n/a")

        # Extract task id from structured content or content.
        task_id = None
        sc = getattr(res, "structured_content", None)
        if isinstance(sc, dict):
            task = sc.get("task") or {}
            task_id = task.get("taskId") or task.get("task_id") or sc.get("taskId") or sc.get("task_id")
        if not task_id and res.content:
            # fall back: parse text content as JSON
            for b in res.content:
                txt = getattr(b, "text", "")
                try:
                    import json
                    obj = json.loads(txt)
                    task = obj.get("task", {}) if isinstance(obj, dict) else {}
                    task_id = task.get("taskId") or task.get("task_id")
                    if task_id:
                        break
                except Exception:  # noqa: BLE001
                    continue
        if not task_id:
            # last resort: print raw
            print("  raw content:", [getattr(b, "text", "")[:300] for b in res.content])

        print("Task id:", task_id)
        if not task_id:
            print("Could not extract task_id; aborting.")
            return

        # Poll until terminal.
        terminal = {"completed", "failed", "cancelled"}
        while True:
            _data = {"method": "tasks/get", "params": {"taskId": task_id}}
            _opts = {}
            client.session._stamp(_data, _opts)
            r = await client.session._dispatcher.send_raw_request("tasks/get", _data["params"])
            # r is a pydantic model or dict
            status = getattr(r, "status", None) or (r.get("status") if isinstance(r, dict) else None)
            msg = getattr(r, "status_message", None) or (r.get("status_message") if isinstance(r, dict) else None)
            print(f"  poll: status={status} {msg or ''}")
            if status in terminal:
                break
            await asyncio.sleep(1)

        # Fetch final result.
        _data2 = {"method": "tasks/result", "params": {"taskId": task_id}}
        _opts2 = {}
        client.session._stamp(_data2, _opts2)
        rr = await client.session._dispatcher.send_raw_request("tasks/result", _data2["params"])
        print("Final result:", rr)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python 02_tasks_client.py <server_script>")
        sys.exit(1)
    asyncio.run(main())
