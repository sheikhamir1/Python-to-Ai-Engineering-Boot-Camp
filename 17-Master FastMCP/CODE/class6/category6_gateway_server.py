"""Category 6 — Component Transformation: "API Gateway Server"

Problem:
    When I compose servers I get name conflicts.  I have hundreds of tools
    and can't send them all to the LLM.  I need to rename tools, expose
    resources-as-tools, or let an LLM write code that orchestrates my tools.
    How do I reshape the component surface?

This file is the SERVER part.  It demonstrates:
    - Mounting three sub-servers under namespaces
    - ``Namespace`` transform to add a global prefix
    - ``ToolTransform`` to rename/reshape a specific tool
    - ``RegexSearchTransform`` to replace a large catalog with search
    - Visibility: disable by tag, enable per-session via ``ctx.enable_components``
    - ``ResourcesAsTools`` and ``PromptsAsTools`` transforms

Run it with:
    fastmcp run category6_gateway_server.py
"""
from __future__ import annotations

"""
(General)
Route requests to different backend services.
Handle authentication and authorization.
Apply rate limits.
Manage logging and monitoring.
Combine responses from multiple services.
Provide a unified interface to clients.

(Our Project)
3 -> Server -> Client

@mac.tool()
@mac.resource()
@mac.prompt()

on server - charge() -> what client see - billing_pay()
on server - 500 tools() -> what client see - search_tools()

our project use :-
1.NameSpace
2.Tool
3.Visibility
4.Resource_as_tools
5.prompt_as_tools
6.Regex_search

#NOTE 
The important thing is that transformation changes the exposed component surface. It doesn't necessarily change the underlying business logic.

billing   -> get_add()
inventory -> get_add()
Admin     -> get_add()

gw


@billing.tool()
def charge(amount: float):
    return {"status": "charged"}

gw_billing_charge -> 

20 result 

you have 100 tools and you want to transform only 20


gw_billing_charge
"""

from typing import Annotated, Any

from fastmcp import Context, FastMCP
from fastmcp.server.transforms import (
    Namespace,
    PromptsAsTools,
    ResourcesAsTools,
    ToolTransform,
)
from fastmcp.server.transforms.search.regex import RegexSearchTransform
from fastmcp.server.transforms.tool_transform import ToolTransformConfig

# ---------------------------------------------------------------------------
# Sub-server 1 — Billing
# ---------------------------------------------------------------------------
billing = FastMCP("billing-server")

@billing.tool(tags={"public"})
def charge(amount: Annotated[float, "Amount to charge"]) -> dict[str, Any]:
    """Charge a customer the given amount.

    Args:
        amount: The amount to charge.

    Returns:
        A receipt dict.
    """
    return {"status": "charged", "amount": amount, "receipt_id": "r-1"}


@billing.tool(tags={"admin"})
def refund(receipt_id: Annotated[str, "Receipt to refund"]) -> dict[str, Any]:
    """Refund a previous charge (admin only).

    Args:
        receipt_id: The receipt to refund.

    Returns:
        A refund confirmation.
    """
    return {"status": "refunded", "receipt_id": receipt_id}


@billing.resource("billing://rates")
def billing_rates() -> dict[str, float]:
    """Return current billing rates."""
    return {"standard": 0.05, "premium": 0.03}


@billing.prompt()
def billing_summary(period: Annotated[str, "Reporting period"]) -> str:
    """Generate a billing summary prompt."""
    return f"Summarise billing for period: {period}"


# ---------------------------------------------------------------------------
# Sub-server 2 — Inventory
# ---------------------------------------------------------------------------

inventory = FastMCP("inventory-server")


@inventory.tool(tags={"public"})
def stock(item: Annotated[str, "Item name"]) -> int:
    """Return stock level for *item*.

    Args:
        item: The item to check.

    Returns:
        Units in stock.
    """
    return 42 if item == "widget" else 0


@inventory.tool(tags={"public"})
def reorder(item: Annotated[str, "Item to reorder"], qty: int = 10) -> dict[str, Any]:
    """Create a reorder request.

    Args:
        item: Item to reorder.
        qty: Quantity to order.

    Returns:
        A reorder confirmation.
    """
    return {"item": item, "qty": qty, "status": "ordered"}


# ---------------------------------------------------------------------------
# Sub-server 3 — Admin
# ---------------------------------------------------------------------------

admin = FastMCP("admin-server")


@admin.tool(tags={"admin"})
def reset_db() -> str:
    """Reset the database (admin only, dangerous)."""
    return "database reset"


@admin.tool(tags={"admin"})
def list_users() -> list[str]:
    """List all users (admin only)."""
    return ["alice", "bob", "carol"]


# ---------------------------------------------------------------------------
# Orchestrator with transforms
# ---------------------------------------------------------------------------

mcp = FastMCP("gateway-server")

mcp.mount(billing, namespace="billing")
mcp.mount(inventory, namespace="inventory")
mcp.mount(admin, namespace="admin")

# 1. Namespace transform: prefix everything with "gw_".
mcp.add_transform(Namespace("gw"))

# 2. ToolTransform: rename billing_charge -> billing_pay and tidy description.
mcp.add_transform(
    ToolTransform(
        {
            "gw_billing_charge": ToolTransformConfig(
                name="gw_billing_pay",
                description="Pay (charge) a customer the given amount.",
            )
        }
    )
)

# 3. Visibility: hide admin-tagged tools by default.
mcp.disable(tags={"admin"})

# 4. ResourcesAsTools + PromptsAsTools: expose resources/prompts to tool-only clients.
mcp.add_transform(ResourcesAsTools(mcp))
mcp.add_transform(PromptsAsTools(mcp))

# 5. RegexSearchTransform: collapse the large catalog into a search tool.
mcp.add_transform(RegexSearchTransform(max_results=5, always_visible=["gw_billing_pay","list_resources","read_resource"]))


@mcp.tool()
async def unlock_admin(ctx: Context) -> str:
    """Temporarily enable admin-tagged tools for this session.

    Demonstrates per-session visibility: ``ctx.enable_components`` overrides
    the global disable for the current request's session only.

    Args:
        ctx: The MCP ``Context`` (injected).

    Returns:
        A confirmation message.
    """
    await ctx.enable_components(tags={"admin"})
    return "admin tools enabled for this session"


if __name__ == "__main__":
    mcp.run()
