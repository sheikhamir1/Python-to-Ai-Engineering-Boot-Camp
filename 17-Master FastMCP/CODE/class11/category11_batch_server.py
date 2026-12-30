"""Category 11 — Background Tasks & Asynchronous Execution: "Batch Processing Server"

Problem:
    My tool takes minutes to run.  I can't keep an HTTP connection open,
    and I need progress updates.  Clients should start the task, poll for
    status, and get the result when done — even across server restarts.

This file is the SERVER part.  It demonstrates:
    - Enabling the TasksExtension (in-memory backend for development)
    - Marking a tool as task-capable with ``task=True``
    - ``TaskConfig(mode="required")`` to force task execution
    - Progress reporting via the ``Progress`` dependency
    - ``CurrentDocket()`` / ``CurrentWorker()`` for worker-aware logic

Run it with:
    fastmcp run category11_batch_server.py
"""

from __future__ import annotations

import asyncio
from typing import Annotated, Any

from fastmcp import Context, FastMCP
from fastmcp.server.dependencies import Progress
from fastmcp_tasks.dependencies import CurrentDocket, CurrentWorker
from fastmcp.utilities.tasks import TaskConfig
from fastmcp_tasks import TasksExtension

mcp = FastMCP("batch-server")
mcp.add_extension(TasksExtension())


@mcp.tool(task=True)
async def process_batch(
    items: Annotated[int, "Number of items to process"],
    ctx: Context,
    progress: Progress = Progress(),
) -> dict[str, Any]:
    """Process a batch of items in the background.

    Marked with ``task=True`` so clients can either call it synchronously
    (when the server supports both) or as a background task.  Progress is
    reported through the ``Progress`` dependency, which is Redis-backed when
    running under a Docket worker and in-memory otherwise.

    Args:
        items: How many items to process.
        progress: Injected progress reporter (Docket dependency).

    Returns:
        A summary dict with the count processed.
    """
    await progress.set_total(items)
    for i in range(items):
        await asyncio.sleep(0.1)
        await progress.increment()
        await progress.set_message(f"processed item {i + 1}/{items}")
        await ctx.report_progress(progress=i + 1, total=items, message=f"item {i + 1}")
    return {"processed": items, "status": "done"}


@mcp.tool(task=TaskConfig(mode="required"))
async def required_task(n: int) -> int:
    """A tool that REQUIRES task execution (cannot run synchronously).

    ``TaskConfig(mode="required")`` means the server rejects synchronous
    calls and forces the client into the task polling cycle.

    Args:
        n: Input number.

    Returns:
        n squared.
    """
    await asyncio.sleep(0.2)
    return n * n


@mcp.tool()
def worker_info(docket=CurrentDocket(), worker=CurrentWorker()) -> dict[str, Any]:
    """Report which Docket worker is handling this call (if any).

    Uses ``CurrentDocket()`` and ``CurrentWorker()`` dependencies to
    demonstrate worker-aware logic.

    Args:
        docket: Injected Docket instance.
        worker: Injected worker instance.

    Returns:
        A dict with docket and worker string representations.
    """
    return {
        "docket": str(docket) if docket is not None else None,
        "worker": str(worker) if worker is not None else None,
    }


if __name__ == "__main__":
    mcp.run()
