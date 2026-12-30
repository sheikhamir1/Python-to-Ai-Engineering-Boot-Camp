"""Category 8 — Authentication & Authorization: "Secure Notes API"

Authentication -> AuthN = Verifies Who is The Caller / Who are trying to Access This | status = 401
Authorization  -> AuthZ = What the Verified Caller is Permitted to Do | status = 403

API KEY:-
ePEWJPwewoeawhpwhrpwhrph35p3hp5

JWT = JSON Web Token:-

OAuth (OAuth 2.0):-
authorization protocol/framework that allows a third-party application to access resources on behalf of a user without exposing the user's password.

google AC -> Sign In With Google -> Access Website Resources
User -> ExtraGram (G) (3rd) -> Web Feature Access


Problem:
    My server runs over HTTP and is accessible on the network.  I need to
    verify who is calling (API keys, OAuth, JWTs) and control what
    authenticated users can access.  How do I do this the MCP way?

This file is the SERVER part.  It demonstrates:
    - A custom ``TokenVerifier`` (simple bearer-token validation)
    - ``MultiAuth`` composing two verifiers (users + service accounts)
    - ``require_roles`` for role-based authorization on a tool
    - ``require_scopes`` for scope-based authorization
    - ``get_access_token()`` to read the caller's identity inside a tool
    - A public (unauthenticated) tool alongside protected ones

Run it over HTTP:
    python -c "import uvicorn; from category8_secure_notes_server import mcp; uvicorn.run(mcp.http_app(), host='127.0.0.1', port=8132)"

Notes:
    Tokens accepted:
      - "user-tok"   -> alice (role=user, scopes notes:read/notes:write)
      - "admin-tok"  -> admin (role=admin, scopes notes:read/notes:write/notes:admin)
      - "svc-tok"    -> backup-bot (role=service, scopes notes:read)

RBAC -> Role Base Access Control
"""

from __future__ import annotations

from typing import Annotated, Any

from fastmcp import FastMCP
from fastmcp.server.auth import AccessToken, MultiAuth, TokenVerifier, require_roles, require_scopes
from fastmcp.server.dependencies import get_access_token

# ---------------------------------------------------------------------------
# Verifier 1 — interactive users
# ---------------------------------------------------------------------------


class UserVerifier(TokenVerifier):
    """Verify tokens for interactive human users."""

    async def verify_token(self, token: str) -> AccessToken | None:
        users = {
            "user-tok": AccessToken(
                token=token,
                client_id="user1",
                scopes=["notes:read", "notes:write"],
                claims={"role": "user", "name": "alice"},
            ),
            "admin-tok": AccessToken(
                token=token,
                client_id="admin1",
                scopes=["notes:read", "notes:write", "notes:admin"],
                claims={"role": "admin", "name": "admin"},
            ),
        }
        # print("users.get(token)", users)
        return users.get(token)


# ---------------------------------------------------------------------------
# Verifier 2 — service accounts (machine-to-machine)
# ---------------------------------------------------------------------------


class ServiceVerifier(TokenVerifier):
    """Verify tokens for automated service accounts."""

    async def verify_token(self, token: str) -> AccessToken | None:
        if token == "svc-tok":
            return AccessToken(
                token=token,
                client_id="svc1",
                scopes=["notes:read"],
                claims={"role": "service", "name": "backup-bot"},
            )
        return None


# ---------------------------------------------------------------------------
# Compose both verifiers so either kind of token is accepted.
# ---------------------------------------------------------------------------

auth = MultiAuth(verifiers={"user": UserVerifier(), "service": ServiceVerifier()})

mcp = FastMCP("secure-notes", auth=auth)

NOTES: dict[str, str] = {}


@mcp.tool()
def server_info() -> str:
    """Return server metadata (requires authentication)."""
    return "secure-notes v1"


@mcp.tool()
def whoami() -> dict[str, Any]:
    """Return the authenticated caller's identity and scopes."""
    token = get_access_token()
    if token is None:
        return {"error": "unauthenticated"}
    return {
        "name": token.claims.get("name"),
        "role": token.claims.get("role"),
        "scopes": token.scopes,
    }


@mcp.tool()
def add_note(text: Annotated[str, "Note text"]) -> str:
    """Add a note (requires notes:write scope)."""
    token = get_access_token()
    user = token.claims.get("name") if token else "anon"
    NOTES[text] = user or "anon"
    return f"added by {user}"


@mcp.tool()
def list_notes() -> list[str]:
    """List all notes (requires notes:read scope)."""
    return list(NOTES.keys())


@mcp.tool(auth=require_roles("admin", extract=lambda c: c.get("role")))
def admin_stats() -> dict[str, Any]:
    """Admin-only: return note counts per user."""
    from collections import Counter

    counts = Counter(NOTES.values())
    return {"total": len(NOTES), "per_user": dict(counts)}


@mcp.tool(auth=require_scopes("notes:admin"))
def purge_notes() -> str:
    """Scope-gated: requires the notes:admin scope."""
    NOTES.clear()
    return "all notes purged"


if __name__ == "__main__":
    mcp.run()
