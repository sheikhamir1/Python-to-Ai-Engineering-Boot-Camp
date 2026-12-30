from fastmcp import FastMCP
mcp = FastMCP('stdio-server')
@mcp.tool()
def greet(name: str) -> str:
    return f'hello {name} from stdio'
if __name__ == '__main__':
    mcp.run()
