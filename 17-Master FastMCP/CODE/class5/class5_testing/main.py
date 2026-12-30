from pathlib import Path
from fastmcp import FastMCP
from fastmcp.server.providers import FileSystemProvider, SkillsDirectoryProvider

mcp = FastMCP("DEMO - FileSystem & Skills")

mcp.add_provider(FileSystemProvider(Path(__file__).parent / "components"))

mcp.add_provider(SkillsDirectoryProvider(Path(__file__).parent / "skills"))


if __name__ == "__main__":
    mcp.run()