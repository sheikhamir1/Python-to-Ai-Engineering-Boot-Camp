import asyncio
from fastmcp import FastMCP, Client
from fastmcp.server.middleware import Middleware , MiddlewareContext

class PrintMiddleware(Middleware):
    async def on_call_tool(self, context:MiddlewareContext, call_next):
        tool_name = getattr(context.message, "name", "unknown_tool")

        print(f"\n[MIDDLEWARE: BEFORE] Intercepted call to tool: '{tool_name}'")
        print(f"[MIDDLEWARE: BEFORE] Request context details: {context.message}")

        try:
            result = await call_next(context)

            print(f"[MIDDLEWARE: AFTER] Tool '{tool_name}' executed successfully.")
            return result

        except Exception as e:
            print(f"[MIDDLEWARE: ERROR] Tool '{tool_name}' failed with error: {e}")
            raise

mcp = FastMCP("demo-server")

# Attach our custom printing middleware to the server
mcp.add_middleware(PrintMiddleware())

@mcp.tool()
def multiply_numbers(a: int, b: int) -> int:
    """A simple tool to test the middleware interception."""
    print(f"   -> [TOOL EXECUTION] Multiplying {a} and {b} inside the actual tool...")
    return a * b


# Client
async def main():
    """Connects to the server in-memory and calls the tool to trigger prints."""
    print("Starting in-memory client test...")
    
    async with Client(mcp) as client:
        response = await client.call_tool("multiply_numbers", {"a": 4, "b": 5})
        print(f"\n[CLIENT] Final response received by client: {response.data}")

if __name__ == "__main__":
    asyncio.run(main())