import asyncio
from fastmcp import Client

async def main():
    async with Client("http://127.0.0.1:8132/mcp", auth="alice-key") as client:
        res = await client.call_tool("publish_article", {"content":"Test My MCP"})
        print("Result", res.data)

if __name__ == "__main__":
    asyncio.run(main())