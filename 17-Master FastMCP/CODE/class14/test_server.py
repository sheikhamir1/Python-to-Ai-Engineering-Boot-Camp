from fastmcp import FastMCP
from prefab_ui.app import PrefabApp
from prefab_ui.components import (

    Column,Heading, Text, Badge ,Row
)

mcp = FastMCP("Student Management")

@mcp.tool(app=True)
def student_dashboard(name:str) -> PrefabApp:

    with Column(gap=4, css_class="p-6") as view:
        Heading(f"Welcome, {name}!")

        Text("Your Student Dashboard")

        with Row(gap=2, align="center"):
            Text("Account Status")
            Badge("Active", variant="success")

    return PrefabApp(view=view)

if __name__ == "__main__":
    mcp.run()