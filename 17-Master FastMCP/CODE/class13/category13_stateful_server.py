"""Category 13 — Session & Request State: "Stateful Assistant"

Problem:
    The modern MCP protocol is stateless — each request is independent.
    How do I persist a shopping cart, user preferences, or conversation
    history across requests?  And how do I store per-request data (like a
    DB connection a middleware opened) that a tool handler can access?

This file is the SERVER part.  It demonstrates:
    - Request state: middleware sets a request id, tools read it
    - UserSession: per-user memory (requires auth) — remember/recall facts
    - SessionProvider: mint session ids, end sessions
    - SessionId + get_session: a shopping cart keyed by session id
    - Non-serializable state (serializable=False)

Run it over HTTP:
    python -c "import uvicorn; from category13_stateful_server import mcp; uvicorn.run(mcp.http_app(), host='127.0.0.1', port=8136)"

    
SESSIONS:-

Client A -> Rohan -> Project Doc
Client B -> Aliya -> Database Queries

4 Components:-
A -> SessionID -> "session-12345"
B -> SessionProvider -> Session Management
C -> UserSession -> User Current Context Manage
D -> GetSession -> Retrive Context/Info (Get Context) From Current Request


"""

from __future__ import annotations
import time
from typing import Annotated, Any

from fastmcp import Context, FastMCP
from fastmcp.server.auth import AccessToken, TokenVerifier, MultiAuth
from fastmcp.server.dependencies import get_access_token
from fastmcp.server.middleware import Middleware, MiddlewareContext
from fastmcp.server.sessions import SessionId, SessionProvider, UserSession, get_session

# ---------------------------------------------------------------------------
# Auth (reuse SimpleVerifier pattern)
# ---------------------------------------------------------------------------


class UserVerifier(TokenVerifier):
    async def verify_token(self, token: str) -> AccessToken | None:
        users = {
            "alice-tok": AccessToken(
                token=token,
                client_id="alice",
                scopes=["state:read", "state:write"],
                claims={"name": "alice", "role": "user"},
            ),
            "bob-tok": AccessToken(
                token=token,
                client_id="bob",
                scopes=["state:read", "state:write"],
                claims={"name": "bob", "role": "user"},
            ),
        }
        return users.get(token)


mcp = FastMCP("stateful-assistant", auth=UserVerifier())
mcp.add_provider(SessionProvider())

# ---------------------------------------------------------------------------
# Request state: middleware sets a request id, tools read it
# ---------------------------------------------------------------------------

class RequestIdMiddleware(Middleware):
    """Stamp every request with a unique id via request state."""

    async def on_request(self, context: MiddlewareContext, call_next):
        ctx = context.fastmcp_context
        await ctx.set_state("request_id", f"req-{int(time.time() * 1000)}")
        await ctx.set_state("started", time.time(), serializable=False)
        return await call_next(context)
"""
my_state = "req-123"
my_state -> req1 -> "req-123"
my_state -> req2 -> "req-321"
my_state -> req3 -> "req-132"

This Is Called Race Condition
The Main Problem is That Both Requests Are Modifying the same Global varibale.
"""

mcp.add_middleware(RequestIdMiddleware())


@mcp.tool()
async def whoami(ctx: Context) -> dict[str, Any]:
    """Return caller identity + the per-request id set by middleware."""
    token = get_access_token()
    rid = await ctx.get_state("request_id")
    started = await ctx.get_state("started")  # non-serializable, same request
    return {
        "name": token.claims.get("name") if token else None,
        "request_id": rid,
        "started": started,
    }


# ---------------------------------------------------------------------------
# UserSession: per-user memory (requires auth)
# ---------------------------------------------------------------------------


@mcp.tool()
async def remember(fact: Annotated[str, "Fact to remember"], session: UserSession) -> str:
    """Store a fact in the per-user session bucket.

    ``session: UserSession`` is dependency-injected and keyed by the
    authenticated principal, so alice and bob never see each other's facts.
    No ``create_session`` needed.

    Args:
        fact: The fact to store.
        session: Injected per-user session (requires auth).

    Returns:
        Confirmation.
    """
    facts = await session.get("facts", [])
    facts.append(fact)
    await session.set("facts", facts)
    return f"remembered: {fact}"


@mcp.tool()
async def recall(session: UserSession) -> list[str]:
    """Recall all facts stored for this user.

    Args:
        session: Injected per-user session (requires auth).

    Returns:
        List of stored facts.
    """
    return await session.get("facts", [])


# ---------------------------------------------------------------------------
# SessionId: user-managed sessions (shopping cart)
# ---------------------------------------------------------------------------


@mcp.tool()
async def create_cart() -> str:
    """Mint a new session id for a shopping cart."""
    from fastmcp.server.sessions import create_session

    return await create_session()


@mcp.tool()
async def add_item(session_id: SessionId, item: Annotated[str, "Item name"], qty: int = 1) -> dict[str, Any]:
    """Add an item to a cart session.

    Args:
        session_id: Session id from ``create_cart``.
        item: Item to add.
        qty: Quantity.

    Returns:
        Updated cart.
    """
    session = await get_session(session_id)
    cart = await session.get("cart", {})
    cart[item] = cart.get(item, 0) + qty
    await session.set("cart", cart)
    return {"session_id": session_id, "cart": cart}


@mcp.tool()
async def view_cart(session_id: SessionId) -> dict[str, Any]:
    """View the contents of a cart session.

    Args:
        session_id: Session id.

    Returns:
        The cart contents.
    """
    session = await get_session(session_id)
    return {"session_id": session_id, "cart": await session.get("cart", {})}


@mcp.tool()
async def end_cart(session_id: SessionId) -> str:
    """End a cart session (deletes its state).

    Args:
        session_id: Session id to end.

    Returns:
        Confirmation.
    """
    from fastmcp.server.sessions import end_session

    await end_session(session_id)
    return f"session {session_id} ended"


if __name__ == "__main__":
    mcp.run()
