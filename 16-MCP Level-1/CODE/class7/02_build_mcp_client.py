"""
Phase 3.2 — Build an MCP Client (Python) using Gemini
=======================================================
Protocol version: 2026-07-28

THEORY (from official docs)
---------------------------
An MCP CLIENT connects to ONE MCP server, discovers its tools/resources/prompts,
and lets an LLM decide when to call them. Lifecycle:
  1. Launch the server subprocess and open a stdio transport.
  2. `async with Client(...)` owns the whole connection (no manual close).
  3. List tools once connected -> register them with the LLM as function tools.
  4. Chat loop: user query -> LLM -> (optional) tool calls -> execute via server
     -> feed results back to LLM -> final natural-language answer.
  5. Leaving the `async with` block disconnects and shuts the server down.

KEY POINTS FROM DOCS:
  - `StdioServerParameters` is CONFIG, not a connection. `stdio_client()` turns
    it into a transport; `Client` opens it inside `async with`.
  - `call_tool` returns a CallToolResult with `.content` (list of blocks) and
    `.is_error`. A failing tool does NOT raise; it answers with is_error=True,
    so pass that flag to the LLM so it can recover.
  - First response can take up to ~30s (server init + LLM + tool exec).
  - Error handling: check result.is_error; validate server responses; store API
    key in .env (never commit it).

LLM PROVIDER NOTE:
  The official tutorial uses Anthropic (Claude). Here we use Google Gemini
  (model: "gemini-3.1-flash-lite") as requested. The MCP part is identical;
  only the chat/function-calling calls change. Swap the provider freely.

PREREQUISITES:
  - Python 3.10+
  - uv + venv (see Phase 3.1 setup)
  - MCP SDK:  uv add "mcp[cli]"
  - Gemini SDK: uv add google-genai
  - A Gemini API key in .env:  GEMINI_API_KEY=...

ENVIRONMENT (shared, at repo root):
  One .venv at D:\\Youtube\\Python\\17-MCP\\Learning\\.venv is used by all phases.
  Activate:  .venv\\Scripts\\activate
  Install once:  uv pip install "mcp[cli]" google-genai
  Put GEMINI_API_KEY in the root .env file.

RUN:
  uv run client.py path/to/server.py        # python server
  uv run client.py path/to/build/index.js   # node server
  Example (weather server):
      uv run client.py 01_build_mcp_server.py
"""
"""
usecase of google.genai types.
from google import genai
from google.genai import types

client = genai.Client()

response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents='Tell me a story.',
    config=types.GenerateContentConfig(
        temperature=0.7,
        max_output_tokens=500,
        system_instruction="You are a medieval knight."
    )
)

message = types.Content(
    role="user",
    parts=[types.Part.from_text(text="What is the weather like?")]
)


"""

import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import TextContent

load_dotenv()

MODEL = "gemini-3.1-flash-lite"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise SystemExit("GEMINI_API_KEY is not set (put it in .env)")


def server_params(server_script_path: str) -> StdioServerParameters:
    """Describe the subprocess that runs an MCP server.

    Args:
        server_script_path: Path to the server script (.py or .js)
    """
    if server_script_path.endswith(".py"):
        command = sys.executable  # use the same Python that runs this client (has mcp installed)
    elif server_script_path.endswith(".js"):
        command = "node"
    else:
        raise ValueError("Server script must be a .py or .js file")

    return StdioServerParameters(command=command, args=[server_script_path])


async def process_query(client: Client, query: str, gemini, tools) -> str:
    """Process a query using Gemini and available MCP tools.

    Gemini function-calling loop:
      1. Send user query + tool declarations to the model.
      2. If the model returns a function_call, execute it via the MCP server.
      3. Send the function result back; repeat until the model returns text.
    """
    # Build Gemini tool declarations from MCP tool list.
    function_declarations = []
    for t in tools:
        function_declarations.append(
            types.FunctionDeclaration(
                name=t.name,
                description=t.description or "",
                parameters=t.input_schema or {"type": "object", "properties": {}},
            )
        )
    gemini_tools = [types.Tool(function_declarations=function_declarations)] if function_declarations else None

    contents = [types.Content(role="user", parts=[types.Part(text=query)])]

    final_text: list[str] = []
    # Guard against infinite tool loops.
    for _ in range(8):
        response = gemini.models.generate_content(
            model=MODEL,
            contents=contents,
            config=types.GenerateContentConfig(tools=gemini_tools),
        )
        candidate = response.candidates[0]
        parts = candidate.content.parts or []

        # Collect any text + function calls.
        text_parts = [p.text for p in parts if getattr(p, "text", None)]
        func_calls = [p.function_call for p in parts if getattr(p, "function_call", None)]

        if text_parts:
            final_text.extend(text_parts)

        if not func_calls:
            break

        # Execute each requested tool via MCP and build function-response parts.
        contents.append(candidate.content)
        response_parts = []
        for fc in func_calls:
            tool_name = fc.name
            tool_args = dict(fc.args) if fc.args else {}
            final_text.append(f"[Calling tool {tool_name} with args {tool_args}]")

            result = await client.call_tool(tool_name, tool_args)
            # Narrow content blocks to text.
            text_result = "\n".join(
                block.text for block in result.content if isinstance(block, TextContent)
            )
            if result.is_error:
                text_result = f"ERROR: {text_result}"

            response_parts.append(
                types.Part(
                    function_response=types.FunctionResponse(
                        name=tool_name,
                        response={"result": text_result},
                    )
                )
            )

        contents.append(types.Content(role="user", parts=response_parts))

    return "\n".join(final_text)


async def chat_loop(client: Client, gemini, tools) -> None:
    """Run an interactive chat loop."""
    print("\nMCP Client Started!")
    print("Type your queries or 'quit' to exit.")

    while True:
        try:
            query = (await asyncio.to_thread(input, "\nQuery: ")).strip()
        except EOFError:
            break

        if query.lower() == "quit":
            break

        try:
            response = await process_query(client, query, gemini, tools)
            print("\n" + response)
        except Exception as e:  # noqa: BLE001 - demo
            print(f"\nError: {e}")


async def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python client.py <path_to_server_script>")
        sys.exit(1)

    server_script = sys.argv[1]
    gemini = genai.Client(api_key=GEMINI_API_KEY)

    async with Client(stdio_client(server_params(server_script))) as client:
        tool_list = await client.list_tools()
        tools = tool_list.tools
        print("\nConnected to server with tools:", [t.name for t in tools])

        await chat_loop(client, gemini, tools)


if __name__ == "__main__":
    asyncio.run(main())


# ---------------------------------------------------------------------------
# VISUAL FLOW
# ---------------------------------------------------------------------------
#   User -> client -> Gemini (with tool declarations)
#        -> (function_call) -> client -> MCP server (stdio) -> tool result
#        -> client -> Gemini -> final text -> User
#
#   async with Client(...)  == whole connection lifecycle (launch + close)
