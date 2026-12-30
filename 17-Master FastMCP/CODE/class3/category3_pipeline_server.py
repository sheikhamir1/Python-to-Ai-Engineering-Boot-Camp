"""Category 3 — Context, Logging & Progress: "Progressive Data Pipeline"

Problem:
    My tools need to log progress, report how far along a long operation is,
    read other resources mid-execution, or request user input.  How do I
    access MCP protocol features inside a function?

This file is the SERVER part. It demonstrates:
    - Injecting ``Context`` into a tool via type annotation
    - Progress reporting with ``ctx.report_progress()``
    - Logging at all levels (``ctx.debug``, ``ctx.info``, ``ctx.warning``,
      ``ctx.error``)
    - Reading a resource mid-execution via ``ctx.read_resource()``
    - Eliciting user confirmation via ``ctx.elicit()``
    - Request metadata (``ctx.request_id``, ``ctx.client_id``, ``ctx.transport``)
    - Argument completion via ``@mcp.completion``

The server defines one tool: ``run_pipeline`` — a simulated ETL process that
reports progress, logs steps, reads a config resource mid-run, and asks the
user for confirmation before "committing" the result.

Run it with:
    fastmcp run category3_pipeline_server.py
"""
from __future__ import annotations

"""
@mcp.tool() -> it take 10 sec to complete
async def greet(name: str):
    return f"Hello {name}"

response = await ctx.elicit(
    message="Proceed with committing the dataset?",
    response_type=bool,
)
if isinstance(res, AcceptedElicitation):
    print("user accepted")

if isinstance(response, DeclinedElicitation):
    print("User declined")

"""

import asyncio
from typing import Annotated, Any
from fastmcp import Context, FastMCP
from fastmcp.server.context import (
    AcceptedElicitation,
    DeclinedElicitation,
)

mcp = FastMCP("pipeline-server")

@mcp.tool()
async def run_pipeline(
    dataset: Annotated[str, "Name of the dataset to process"],
    ctx: Context,
) -> dict[str, Any]:
    """Simulate a multi-step ETL pipeline with progress, logging, and user confirm.

    The ``Context`` object is **automatically injected** by FastMCP — it is
    never exposed to the client as a tool parameter.  It gives the tool access
    to the MCP protocol's logging, progress, resource-reading, and
    elicitation capabilities.

    Args:
        dataset: Name of the dataset to process.
        ctx: The MCP ``Context`` (injected, not user-supplied).

    Returns:
        A dict summarising the pipeline stages and the final commit decision.
    """
    # --- Request metadata: every request has a unique ID and metadata about
    #     the client connection.  These are useful for audit trails and
    #     debugging which client called which tool.
    await ctx.info(
        f"Starting pipeline for dataset '{dataset}' "
        f"(request_id={ctx.request_id}, client={ctx.client_id}, "
        f"transport={ctx.transport})"
    )

    stages: list[str] = ["extract", "transform", "validate", "commit"]
    results: dict[str, Any] = {"dataset": dataset, "stages": []}

    for i, stage in enumerate(stages, start=1):
        # --- Logging: debug / info / warning / error map to MCP log levels.
        #     Clients can subscribe to log messages at a configurable level.
        await ctx.debug(f"Stage {i}/{len(stages)}: {stage} — beginning")

        # --- Progress: report fractional progress to the client.
        #     The client receives a ProgressNotification which tools like
        #     Claude Desktop can render as a progress bar.
        await ctx.report_progress(
            progress=i,
            total=len(stages),
            message=f"{stage}...",
        )

        if stage == "extract":
            # --- Reading resources inside a tool: the tool can access other
            #     resources registered on the server (or mounted servers)
            #     without the client having to pass them explicitly.
            await ctx.debug("Reading config://app resource mid-pipeline")
            try:
                resource_result = await ctx.read_resource("config://app")
                # ctx.read_resource returns a fastmcp ResourceResult with a
                # `contents` list; each entry is a ResourceContent with a
                # `.content` attribute holding the raw text payload.
                config_text = resource_result.contents[0].content
                await ctx.info(f"Loaded config: {config_text}...")
                results["config_snapshot"] = config_text
            except Exception as exc:
                await ctx.warning(f"Could not read config resource: {exc}")

        if stage == "validate":
            await ctx.warning(
                f"Validation for '{dataset}' produced 0 issues — "
                f"proceeding is safe but review recommended."
            )

        if stage == "commit":
            # --- Elicitation: ask the user for confirmation before a
            #     destructive/final action.  We use `bool` as the response
            #     type so FastMCP auto-generates a yes/no confirmation dialog.
            #     `ctx.elicit` returns AcceptedElicitation, DeclinedElicitation,
            #     or CancelledElicitation.
            response = await ctx.elicit(
                message=f"Pipeline is ready to commit dataset '{dataset}'. Proceed?",
                response_type=bool,
            )
            if isinstance(response, AcceptedElicitation) and response.data:
                await ctx.info("User confirmed commit — writing to storage.")
                results["committed"] = True
            else:
                await ctx.info("User declined or cancelled commit.")
                results["committed"] = False

        results["stages"].append(stage)
        await asyncio.sleep(2)  # simulate I/O work

    await ctx.info(f"Pipeline complete for '{dataset}'.")
    return results


@mcp.completion
async def complete_dataset(
    ref: Any,
    argument: Any,
) -> list[str]:
    """Provide autocomplete suggestions for the ``dataset`` argument.

    When a client (e.g. Claude Desktop) types a value for ``dataset``, the
    MCP ``completion/complete`` method is called.  This handler returns
    suggested values so the user gets dropdown choices as they type.

    Args:
        ref: A reference to the prompt/tool/resource being completed.
        argument: The argument being completed (has ``.name`` and
            ``.value`` attributes).

    Returns:
        A list of string suggestions.
    """
    if argument.name == "dataset":
        datasets = ["sales_q1", "sales_q2", "inventory", "customers", "orders"]
        partial = argument.value.lower()
        return [d for d in datasets if d.startswith(partial)]
    return []


@mcp.resource("config://app")
def app_config() -> dict[str, Any]:
    """Return the application configuration.

    This resource is read mid-pipeline by ``run_pipeline`` to demonstrate
    how tools can access server-side configuration at runtime.
    """
    return {"max_retries": 3, "timeout_seconds": 60}


if __name__ == "__main__":
    mcp.run()
