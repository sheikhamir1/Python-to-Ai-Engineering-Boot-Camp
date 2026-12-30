from fastmcp import FastMCP
from fastmcp.server.auth import AccessToken, MultiAuth, TokenVerifier
from fastmcp.server.dependencies import get_access_token
import uvicorn

# 1. Setup a simple verifier for identity
class NameVerifier(TokenVerifier):
    async def verify_token(self, token: str) -> AccessToken | None:
        if token == "alice-key":
            return AccessToken(token=token, client_id="1", scopes=[], claims={"name": "Alice"})
        elif token == "bob-key":
            return AccessToken(token=token, client_id="2", scopes=[], claims={"name": "Bob"})
        return None

auth = MultiAuth(verifiers={"names": NameVerifier()})
# print("Auth", auth)
mcp = FastMCP("dependency-demo", auth=auth)

# 2. Use get_access_token inside the tool
@mcp.tool()
def publish_article(content: str) -> str:
    """Publishes an article and tags the author."""
    
    # Grab the current caller's token data from the FastMCP request context
    token = get_access_token()
    
    if token is None:
        return f"Article published by Anonymous: '{content}'"
    
    # Extract the custom claim we injected in the Verifier
    author_name = token.claims.get("name", "Unknown")
    print(author_name)
    return f"Article published by {author_name}: '{content}'"

if __name__ == "__main__":
    uvicorn.run(mcp.http_app(), host="127.0.0.1", port=8132)