# Category 20 — Migration & Upgrade Guides

## Problem

I have existing MCP servers built on FastMCP 2.x, FastMCP 3.x, or the bare
MCP Python SDK. How do I migrate to FastMCP 4?

## Why FastMCP 4

FastMCP 4 introduced:
- **Protocol negotiation** — one server serves both legacy and modern
  (2026-07-28) protocol eras via `mode="auto"`.
- **Removed** `ctx.sample()` / `ctx.sample_step()` (server-side LLM
  sampling) — replaced by direct LLM calls or the guard pattern.
- **Session state** — `UserSession`, `SessionId`, `SessionProvider`.
- **Upgraded** to MCP Python SDK v2.
- **New** transforms, providers, apps (Prefab UI), auth providers.

## Breaking changes in FastMCP 4

| Old (v2/v3) | New (v4) |
|-------------|----------|
| `ctx.sample(prompt)` | Call the LLM directly (Gemini/OpenAI) or use guard pattern |
| `ctx.sample_step()` | Removed entirely |
| Single protocol era | `mode="auto"` serves both legacy + modern |
| No session state | `UserSession`, `SessionId`, `SessionProvider` |
| `@mcp.tool()` (basic) | `@mcp.tool(task=..., annotations=..., auth=...)` |
| Manual middleware | Built-in middleware stack + custom `Middleware` |
| No transforms | `Namespace`, `ToolTransform`, `VersionFilter`, search transforms |
| No providers | `LocalProvider`, `FileSystemProvider`, `ProxyProvider`, `SkillsDirectoryProvider` |
| No apps | `FastMCPApp`, Prefab UI, Generative UI, custom HTML |

## Migration paths

### From FastMCP 3

1. Replace `ctx.sample()` / `ctx.sample_step()` with direct LLM calls
   (see `trip_summary` in Category 12) or the guard pattern.
2. Update `ctx.elicit()` usage — works on legacy connections; for modern
   protocol use the guard pattern (`InputRequiredResult`).
3. Add `mode="auto"` (default) for protocol negotiation.
4. Adopt session state (`UserSession`/`SessionId`) if you stored state
   manually.
5. Update imports: `ToolError` is now in `fastmcp.exceptions`.

### From FastMCP 2

1. Decorator signatures changed — `@mcp.tool` now accepts `task`,
   `annotations`, `auth`, `timeout`.
2. Context injection: `ctx: Context` is auto-injected and excluded from
   schema (same as before, but stricter typing).
3. Resources/prompts: use `@mcp.resource` / `@mcp.prompt` (unchanged
   mostly, but `Message` role is `user`/`assistant` only — no `system`).
4. Middleware: new `Middleware` base class with hooks.

### From raw MCP Python SDK (v1 or v2)

1. Replace low-level `Server` + `@server.call_tool()` handlers with
   `FastMCP` + `@mcp.tool()` decorators.
2. Schemas auto-generated from type annotations (no manual JSON schema).
3. Use `Client(server)` in-memory transport for testing.
4. Lifespans, providers, transforms are FastMCP-only features.

## Testing the migrated server

Always test with the in-memory client:

```python
from fastmcp import Client
async with Client(mcp) as client:
    r = await client.call_tool("my_tool", {"arg": "value"})
    assert r.data == expected
```

Run with pytest + pytest-asyncio.

---

*See `category20_migrated_server.py` and `category20_client.py` for a
concrete before/after example.*
EOF