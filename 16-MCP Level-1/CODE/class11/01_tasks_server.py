r"""
Phase 6.1 — Tasks Extension Server (Python)
==========================================
Protocol version: 2026-07-28

THEORY (from tasks overview)
---------------------------
MCP Tasks let servers return a durable handle (taskId) instead of blocking on
long-running operations. Clients poll tasks/get for status (working,
input_required, completed, failed, cancelled) and fetch the final result via
tasks/result. Tasks survive disconnects (crash resilience).

This server implements the Tasks extension as an Extension subclass:
  - identifier: io.modelcontextprotocol/tasks
  - tools: start_job(duration) -> returns CreateTaskResult (resultType="task")
  - methods: tasks/get, tasks/result, tasks/cancel, tasks/list

WHAT WE BUILD
-------------
A stdio MCP server exposing:
  - start_job(duration)  -> creates a background task, returns a task handle
  - (tasks/get, tasks/result, tasks/cancel, tasks/list handled via extension)

RUN (from repo root, shared .venv):
  Server alone:
      .venv\Scripts\python "Phase 8\01_tasks_server.py"
  Client (spawns server):
      .venv\Scripts\python "Phase 8\02_tasks_client.py" "Phase 8\01_tasks_server.py"
  Inspector:
      npx @modelcontextprotocol/inspector --cli .venv\Scripts\python "Phase 8\01_tasks_server.py" --protocol-era modern --method tools/list

RULES TO REMEMBER:
  - Python 3.10+; shared root .venv.
  - NEVER print() in a stdio server.
  - Task state is keyed by taskId (explicit ID), not connection identity
    (stateless protocol).
  - Tasks extension is opt-in: client must declare it in capabilities.
"""
"""
ToolBinding(
    fn=get_weather,
    kwargs={
        "name": "get_weather",
        "description": "Retrieve weather information",
    },
)
"""
"""
@server.tool()
async def process_document(ctx: Context) -> str:
    await ctx.info("Starting document processing")

    # Perform your processing here.

    await ctx.info("Document processing completed")
    return "Done"
"""

"""
task = Task(
    task_id="task-123",
    status="working",
    created_at="2026-10-30T01:00:00Z",
    last_updated_at="2026-10-30T01:00:00Z",
    ttl=60000,
)
"""
"""
from mcp_types import RequestParams

class GetExampleParams(RequestParams):
    example_id: str
"""

import logging
import sys
import uuid
from datetime import datetime, timezone
from typing import Any

from mcp.server import MCPServer
from mcp.server.extension import Extension, MethodBinding, ToolBinding
from mcp.server.mcpserver.context import Context
from mcp.types import (
    CancelTaskRequestParams,
    CancelTaskResult,
    CreateTaskResult,
    GetTaskRequestParams,
    GetTaskResult,
    ListTasksResult,
    Task,
    TaskStatus,
)
from mcp_types import RequestParams

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, stream=sys.stderr)

# ---------------------------------------------------------------------------
# Shared task store (keyed by taskId, not connection)
# ---------------------------------------------------------------------------
TASKS: dict[str, dict[str, Any]] = {}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def make_task(task_id: str, status: TaskStatus = "working") -> Task:
    return Task(
        task_id=task_id,
        status=status,
        status_message="",
        created_at=now_iso(),
        last_updated_at=now_iso(),
        ttl=60000,
        poll_interval=1000,
    )


def run_job_sync(task_id: str, duration: int) -> None:
    """Background job (threaded) so it survives request completion."""
    try:
        import time
        time.sleep(duration)
        TASKS[task_id]["status"] = "completed"
        TASKS[task_id]["result"] = f"Job finished after {duration}s"
        TASKS[task_id]["task"].status = "completed"
        TASKS[task_id]["task"].status_message = "done"
        TASKS[task_id]["task"].last_updated_at = now_iso()
        logger.info("task %s completed", task_id)
    except Exception as e:  # noqa: BLE001
        TASKS[task_id]["status"] = "failed"
        TASKS[task_id]["error"] = str(e)
        TASKS[task_id]["task"].status = "failed"
        TASKS[task_id]["task"].status_message = str(e)
        TASKS[task_id]["task"].last_updated_at = now_iso()
        logger.warning("task %s failed: %s", task_id, e)


def schedule_job(task_id: str, duration: int) -> None:
    import threading
    t = threading.Thread(target=run_job_sync, args=(task_id, duration), daemon=True)
    t.start()


# ---------------------------------------------------------------------------
# Tasks Extension
# ---------------------------------------------------------------------------
class TasksExt(Extension):
    identifier = "io.modelcontextprotocol/tasks"

    def settings(self) -> dict[str, Any]:
        return {}

    def tools(self):
        async def start_job(ctx: Context, duration: int = 7) -> CreateTaskResult:
            """Start a long-running job and return a task handle (does not block)."""
            task_id = str(uuid.uuid4())
            task = make_task(task_id, "working")
            TASKS[task_id] = {
                "task": task,
                "status": "working",
                "duration": duration,
                "result": None,
                "error": None,
            }
            # Schedule background work.
            schedule_job(task_id, duration)
            logger.info("created task %s (duration=%s)", task_id, duration)
            return CreateTaskResult(task=task)

        return (ToolBinding(fn=start_job, kwargs={}),)

    def methods(self):
        async def tasks_get(ctx, params):
            task_id = params.task_id
            entry = TASKS.get(task_id)
            if not entry:
                return {"error": f"task {task_id} not found"}
            t = entry["task"]
            t.status = entry["status"]
            t.last_updated_at = now_iso()
            return t  # Task (BaseModel) -> HandlerResult

        async def tasks_result(ctx, params):
            task_id = params.task_id
            entry = TASKS.get(task_id)
            if not entry:
                return {"error": f"task {task_id} not found"}
            if entry["status"] != "completed":
                return {"status": entry["status"], "message": "not completed yet"}
            return {"result": entry["result"]}

        async def tasks_cancel(ctx, params):
            task_id = params.task_id
            entry = TASKS.get(task_id)
            if not entry:
                return {"error": f"task {task_id} not found"}
            # cooperative cancellation
            entry["status"] = "cancelled"
            entry["task"].status = "cancelled"
            entry["task"].last_updated_at = now_iso()
            return entry["task"]

        async def tasks_list(ctx, params):
            return ListTasksResult(tasks=[e["task"] for e in TASKS.values()])

        return (
            MethodBinding(method="tasks/get", params_type=GetTaskRequestParams, handler=tasks_get),
            MethodBinding(method="tasks/result", params_type=GetTaskRequestParams, handler=tasks_result),
            MethodBinding(method="tasks/cancel", params_type=CancelTaskRequestParams, handler=tasks_cancel),
            MethodBinding(method="tasks/list", params_type=RequestParams, handler=tasks_list),
        )


mcp = MCPServer("tasks-lab", version="1.0.0", extensions=[TasksExt()])


if __name__ == "__main__":
    logger.info("Tasks MCP server starting on stdio...")
    mcp.run(transport="stdio")
