r"""
Phase 5.2 — Remote MCP Server with Bearer Token Auth (Streamable HTTP)
=====================================================================
Protocol version: 2026-07-28

THEORY (from authorization tutorial + local-server-security)
-----------------------------------------------------------
Authorization in MCP secures remote (HTTP) servers. OAuth 2.1 is the standard
flow, but for a runnable demo we use a STATIC bearer token verifier (no
Keycloak/Docker needed). Swap the verifier for IntrospectionTokenVerifier +
Keycloak to get real OAuth (see Phase 5/02_authorization_setup.md notes).

Flow demonstrated:
  1. Client connects without token -> server returns 401 + WWW-Authenticate
     with resource_metadata pointing at /.well-known/oauth-protected-resource
  2. Client fetches PRM doc -> learns authorization_servers + scopes
  3. Client sends Authorization: Bearer <token> -> server validates via
     token_verifier.verify_token -> processes request.

This server uses the SDK's MCPServer with AuthSettings + a TokenVerifier.
The PRM document and 401 challenge are published automatically by the SDK.

WHAT WE BUILD
-------------
A Streamable HTTP MCP server on localhost:3000 exposing:
  - add(a, b)       -> addition
  - multiply(x, y)  -> multiplication
Protected by a static bearer token (default: "demo-token-123").

RUN (from repo root, shared .venv):
  Start server:
      .venv\Scripts\python "Phase 5\02_remote_auth_server.py"
  Client (new terminal):
      .venv\Scripts\python "Phase 5\03_remote_auth_client.py"
  Override token:
      $env:MCP_DEMO_TOKEN="my-secret"; .venv\Scripts\python "Phase 5\02_remote_auth_server.py"

RULES TO REMEMBER:
  - Python 3.10+; shared root .venv.
  - Streamable HTTP transport; auth only applies to HTTP (stdio uses env creds).
  - Token verifier returns AccessToken or None. Never log tokens.
  - In production: use real OAuth (Keycloak/Auth0), HTTPS, short-lived tokens,
    audience validation, least-privilege scopes.
"""

import logging
import os
from typing import Any

from pydantic import AnyHttpUrl

from mcp.server import MCPServer
from mcp.server.auth.provider import AccessToken, TokenVerifier
from mcp.server.auth.settings import AuthSettings

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, stream=__import__("sys").stderr)

HOST = os.getenv("HOST", "localhost")
PORT = int(os.getenv("PORT", "3000"))
# Demo token (NOT for production). Override via MCP_DEMO_TOKEN.
DEMO_TOKEN = os.getenv("MCP_DEMO_TOKEN", "demo-token-123")
ISSUER = os.getenv("AUTH_ISSUER", "http://localhost:8080/realms/master/")


class StaticTokenVerifier(TokenVerifier):
    """Minimal verifier accepting a single demo token.

    Replace with IntrospectionTokenVerifier (Keycloak/Auth0) in production.
    """

    async def verify_token(self, token: str) -> AccessToken | None:
        if token != DEMO_TOKEN:
            logger.warning("rejected token (mismatch)")
            return None
        return AccessToken(
            token=token,
            client_id="demo-client",
            scopes=["mcp:tools"],
            expires_at=None,
            resource=f"http://{HOST}:{PORT}",
            subject="demo-user",
            claims={"scope": "mcp:tools"},
        )


def create_server() -> MCPServer:
    verifier = StaticTokenVerifier()
    app = MCPServer(
        name="MCP Auth Demo Server",
        instructions="Demo server protected by a static bearer token.",
        debug=True,
        token_verifier=verifier,
        auth=AuthSettings(
            issuer_url=AnyHttpUrl(ISSUER),
            required_scopes=[],
            resource_server_url=AnyHttpUrl(f"http://{HOST}:{PORT}"),
            validate_token_resource=False,
        ),
    )

    @app.tool()
    async def add(a: float, b: float) -> dict[str, Any]:
        """Add two numbers (requires valid bearer token)."""
        return {"operation": "addition", "a": a, "b": b, "result": a + b}

    @app.tool()
    async def multiply(x: float, y: float) -> dict[str, Any]:
        """Multiply two numbers (requires valid bearer token)."""
        return {"operation": "multiplication", "x": x, "y": y, "result": x * y}

    return app


def main() -> int:
    server = create_server()
    logger.info("Starting auth-protected MCP server on http://%s:%s", HOST, PORT)
    logger.info("Demo token: %s", DEMO_TOKEN)
    server.run(transport="streamable-http", host=HOST, port=PORT, streamable_http_path="/")
    return 0


if __name__ == "__main__":
    exit(main())
