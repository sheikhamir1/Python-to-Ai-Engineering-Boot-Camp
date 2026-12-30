"""Category 16 — Ready-Made UI Providers: "Multi-Step Workflow App"

Problem:
    I need common interactive patterns — human approval gates, choice
    buttons, drag-and-drop file uploads, structured form input — but I
    don't want to build each from scratch.  How do I add these with
    minimal code?

This file is the SERVER part.  It demonstrates:
    - ``Choice`` provider: clickable option selection
    - ``FileUpload`` provider: drag-and-drop upload
    - ``Approval`` provider: human-in-the-loop confirmation
    - ``FormInput`` provider: Pydantic model -> validated form
    - Each registers an entry-point tool (model-visible) + backend tool
      (app-only) automatically

Run it with:
    fastmcp run category16_workflow_server.py
    # or preview: fastmcp dev apps
"""

from __future__ import annotations
from pydantic import BaseModel, Field

from fastmcp import FastMCP
from fastmcp.apps.approval import Approval
from fastmcp.apps.choice import Choice
from fastmcp.apps.file_upload import FileUpload
from fastmcp.apps.form import FormInput

mcp = FastMCP("workflow-assistant")

# 1. Choice: pick a deployment environment
mcp.add_provider(
    Choice(
        name="Environment",
        title="Select Deployment Environment",
    )
)

# 2. FileUpload: upload a config file
mcp.add_provider(
    FileUpload(
        name="ConfigUpload",
        title="Upload Config File",
        description="Drop your deployment config (JSON/YAML) here.",
        max_file_size=1_000_000,
    )
)

# 3. Approval: confirm before deploying
mcp.add_provider(
    Approval(
        name="DeployApproval",
        title="Approve Deployment",
        approve_text="Deploy",
        reject_text="Abort",
    )
)

# 4. FormInput: structured bug report
class BugReport(BaseModel):
    title: str = Field(..., description="Bug title")
    severity: str = Field(..., description="low / medium / high / critical")
    description: str = Field(..., description="What happened?")

mcp.add_provider(
    FormInput(
        model=BugReport,
        name="BugReport",
        title="File a Bug Report",
        submit_text="Submit Report",
        send_message=True,
    )
)


@mcp.tool()
def deploy_status() -> str:
    """Report the overall workflow status."""
    return "workflow ready: choose env -> upload config -> approve -> file bug"


if __name__ == "__main__":
    mcp.run()
