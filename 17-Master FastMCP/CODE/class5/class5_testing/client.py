import asyncio
from fastmcp import Client

from class5.class5_testing.main import mcp

async def main():
    async with Client(mcp) as client:

        # Discover available tools
        tools = await client.list_tools()

        for tool in tools:
            print(tool.name)

        # Execute the discovered tool
        result = await client.call_tool(
            "add",
            {"a": 10, "b": 20}
        )

        print(result.data)


        # check prompt & resource
        resources = await client.list_resources()
        print(f"\n[Resources Found: {len(resources)}]")
        for resource in resources:
            print(f" - Name: {resource.name}")
            print(f"   URI: {resource.uri}")
            print(f"   Description: {resource.description}")

        prompts = await client.list_prompts()
        print(f"\n[Prompts Found: {len(prompts)}]")
        for prompt in prompts:
            print(f" - Name: {prompt.name}")
            print(f"   Description: {prompt.description}") 


        # Read the skills
        print("Using Skills")
        skill_result = await client.read_resource("skill://calculator-guide/SKILL.md")
        print(skill_result[0].text)

asyncio.run(main())