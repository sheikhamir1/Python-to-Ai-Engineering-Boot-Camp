"""Category 14 — Interactive Apps with Prefab UI: "Team Directory App"

Problem:
    My tools return raw JSON that's hard to read.  I want to show the LLM
    and user a nice table, chart, or dashboard with interactive filtering,
    sorting, and forms — all rendered in their conversation.

This file is the SERVER part.  It demonstrates:
    - Declaring a ``FastMCPApp`` with an entry point (``@app.ui``) and
      backend tools (``@app.tool``)
    - Building UIs with Prefab components (DataTable, BarChart, Card, Form)
    - Reactive client-side state (``state``, ``SetState``, ``ShowToast``)
    - ``CallTool`` with function references (composition-safe)
    - Pydantic-generated forms via ``Form.from_model``
    - Returning a ``PrefabApp`` from the entry point

Run it with:
    pip install "fastmcp[apps]"
    
    fastmcp run category14_team_directory_server.py
    # or preview: fastmcp dev apps

To STOP Running server:-
netstat -ano | findstr :8000
taskkill /PID YOUR_PID /F

Use Different Port:-
# Example Flag
--mcp-port 8001 


Run Inspector:-
fastmcp dev inspector server.py

"""

from __future__ import annotations

"""
fastMCP -> Builds MCP Server And Expose Tools to AI Models
prefab -> Builds the Visual Interface For Those Tools
prefab UI App -> An Interactive Application That Combines the UI with Our MCP Tools

React , HTML , Css JavaScript

{
    Temperature: 28°C,
    Humidity: 65%,
    Condition: Cloudy
}
"""


from typing import Annotated

from pydantic import BaseModel, Field

from fastmcp import FastMCP
from fastmcp.apps.app import FastMCPApp
from prefab_ui.actions import SetState, ShowToast
from prefab_ui.rx import STATE
from prefab_ui.actions.mcp import CallTool
from prefab_ui.app import PrefabApp
from prefab_ui.components import (
    Badge,
    Card,
    CardContent,
    CardHeader,
    CardTitle,
    Column,
    DataTable,
    DataTableColumn,
    Form,
    H2,
    Muted,
    Row,
)
from prefab_ui.components.charts import BarChart, ChartSeries
from prefab_ui.components.control_flow import If

# ---------------------------------------------------------------------------
# Data store
# ---------------------------------------------------------------------------

EMPLOYEES: list[dict] = [
    {"name": "Alice", "department": "Engineering", "salary": 90000},
    {"name": "Bob", "department": "Sales", "salary": 75000},
    {"name": "Carol", "department": "Engineering", "salary": 95000},
    {"name": "Dave", "department": "HR", "salary": 65000},
]


class Employee(BaseModel):
    """Schema for adding a new employee."""

    name: str = Field(..., description="Employee name")
    department: str = Field(..., description="Department")
    salary: int = Field(..., description="Annual salary")



# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastMCPApp("team-directory")
mcp = FastMCP("team-directory-server")
mcp.add_provider(app)


# --- Backend tools (app-only by default) ---


@app.tool
def list_employees() -> list[dict]:
    """Return all employees."""
    return list(EMPLOYEES)


@app.tool
def add_employee(data: dict) -> list[dict]:
    """Add a new employee and return the updated list.

    The Prefab form auto-fills a ``data`` dict with the form fields.
    """
    EMPLOYEES.append({"name": data["name"], "department": data["department"], "salary": int(data["salary"])})
    return list(EMPLOYEES)


@app.tool
def department_counts() -> dict[str, int]:
    """Return employee counts per department."""
    counts: dict[str, int] = {}
    for e in EMPLOYEES:
        counts[e["department"]] = counts.get(e["department"], 0) + 1
    return counts


# --- Entry point (model-visible) ---


@app.ui()
def team_directory() -> PrefabApp:
    """Show the team directory: a searchable table, a department bar chart,
    and a form to add employees."""
    counts = {}
    for e in EMPLOYEES:
        counts[e["department"]] = counts.get(e["department"], 0) + 1
    chart_data = [{"department": d, "count": c} for d, c in counts.items()]

    with Card(css_class="max-w-4xl mx-auto") as view:
        with CardHeader():
            CardTitle("Team Directory")

        with CardContent(), Column(gap=4):
            # Department bar chart
            BarChart(
                data=chart_data,
                series=[ChartSeries(data_key="count", label="Employees")],
                x_axis="department",
            )

            # Employee table
            DataTable(
                columns=[
                    DataTableColumn(key="name", header="Name", sortable=True),
                    DataTableColumn(key="department", header="Department", sortable=True),
                    DataTableColumn(key="salary", header="Salary", sortable=True),
                ],
                rows=EMPLOYEES,
                search=True,
                search_placeholder="Search employees...",
                paginated=True,
                page_size=5,
            )

            # Add employee form
            H2("Add Employee")
            Form.from_model(
                Employee,
                submit_label="Add",
                on_submit=CallTool(
                    "add_employee",
                    on_success=[
                        SetState("submitted", True),
                        ShowToast("Employee added!"),
                    ],
                ),
            )

    return PrefabApp(view=view, state={"submitted": False})


if __name__ == "__main__":
    mcp.run()


"""


"""