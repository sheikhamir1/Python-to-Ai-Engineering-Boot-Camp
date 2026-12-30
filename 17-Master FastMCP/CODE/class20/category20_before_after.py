"""Category 20 -- Migration: Before (v3) vs After (v4) side-by-side reference.

This file shows, for each breaking change, the OLD code that no longer
works in FastMCP 4 (in comments) next to the NEW code that does work.
It is documentation, not a runnable server.  The runnable migrated server
is in category20_migrated_server.py.
"""

# =========================================================================
# 1. ctx.sample()  ->  direct LLM call
# =========================================================================
# OLD (FastMCP 3) -- ctx.sample() was removed in v4:
#
#     @mcp.tool()
#     async def summarize(text: str, ctx: Context) -> str:
#         result = await ctx.sample(f"Summarize: {text}")   # REMOVED
#         return result.text
#
# NEW (FastMCP 4) -- call the LLM directly:
#
#     @mcp.tool()
#     async def summarize(text: str, ctx: Context) -> str:
#         import google.generativeai as genai
#         genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
#         model = genai.GenerativeModel(os.getenv("GEMINI_MODEL").strip('"'))
#         def _gen():
#             return model.generate_content(f"Summarize: {text}")
#         return (await asyncio.to_thread(_gen)).text.strip()

# =========================================================================
# 2. ctx.sample_step()  ->  guard pattern
# =========================================================================
# OLD (FastMCP 3) -- ctx.sample_step() was removed:
#
#     @mcp.tool()
#     async def book(ctx: Context) -> str:
#         step = await ctx.sample_step("Where to?")   # REMOVED
#         return f"Booked to {step.text}"
#
# NEW (FastMCP 4) -- guard pattern (return InputRequiredResult, retry):
#
#     @mcp.tool()
#     async def book(ctx: Context) -> str:
#         if ctx.input_responses is None:
#             return InputRequiredToolResult(InputRequiredResult(
#                 input_requests={"dest": ElicitRequest(...)},
#                 request_state="ask_dest",
#             ))
#         dest = ctx.input_responses["dest"].content["value"]
#         return f"Booked to {dest}!"

# =========================================================================
# 3. ToolError import location
# =========================================================================
# OLD:  from fastmcp import ToolError            # moved in v4
# NEW:  from fastmcp.exceptions import ToolError

# =========================================================================
# 4. Tool annotations
# =========================================================================
# OLD:  @mcp.tool()
# NEW:  @mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})

# =========================================================================
# 5. Session state (new in v4)
# =========================================================================
# OLD: no built-in session state (use a global dict)
# NEW:
#     @mcp.tool()
#     async def remember(fact: str, session: UserSession) -> str:
#         facts = await session.get("facts", [])
#         facts.append(fact)
#         await session.set("facts", facts)
#         return f"remembered: {fact}"

# =========================================================================
# 6. Protocol negotiation (new in v4)
# =========================================================================
# OLD: single protocol era
# NEW: FastMCP("name") defaults to mode="auto" (both legacy + modern)

# =========================================================================
# 7. Middleware (new in v4)
# =========================================================================
# OLD: no middleware framework
# NEW:
#     class AuditMiddleware(Middleware):
#         async def on_call_tool(self, context, call_next):
#             return await call_next(context)
#     mcp.add_middleware(AuditMiddleware())

# =========================================================================
# 8. Transforms (new in v4)
# =========================================================================
#     mcp.add_transform(Namespace("gw"))
#     mcp.add_transform(ToolTransform({...}))
#     mcp.disable(tags={"admin"})

# =========================================================================
# 9. Providers (new in v4)
# =========================================================================
#     mcp.mount(child, namespace="weather")
#     mcp.add_provider(FileSystemProvider("./components"))
#     mcp.add_provider(SkillsDirectoryProvider("./skills"))

# =========================================================================
# 10. Apps (new in v4)
# =========================================================================
#     app = FastMCPApp("my-app")
#     @app.ui()
#     def dashboard() -> PrefabApp: ...

# =========================================================================
# Summary
# =========================================================================
# - ctx.sample() / ctx.sample_step() removed -> direct LLM call / guard pattern
# - ToolError moved to fastmcp.exceptions
# - Tool annotations added
# - Session state added (UserSession, SessionId, SessionProvider)
# - Protocol negotiation added (mode="auto")
# - Middleware, transforms, providers, apps all new in v4
# - No automated migration tool: edit code by hand, use this file + guide
