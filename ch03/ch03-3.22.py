import asyncio
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import TextContent, Tool
from tool_definition import format_tool_definition

# Load TAVILY_API_KEY from .env in the parent directory (repository root)
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

server_params = StdioServerParameters(
    command="npx",
    args=["-y", "tavily-mcp@latest"],
    env={"TAVILY_API_KEY": os.environ["TAVILY_API_KEY"]},
)


def mcp_tools_to_openai(tools: list[Tool]) -> list[dict]:
    """Convert MCP tool definitions into the OpenAI function-calling format."""
    return [
        format_tool_definition(tool.name, tool.description or "", tool.inputSchema)
        for tool in tools
    ]


async def main():
    # Both context managers shut down the session and the npx subprocess on exit,
    # even if an exception is raised inside the block.
    async with (
        stdio_client(server_params) as (read, write),
        ClientSession(read, write) as session,
    ):
        await session.initialize()

        # List available tools
        tools = await session.list_tools()
        print("Available tools:")
        for tool in tools.tools:
            print(f"  - {tool.name}: {(tool.description or '').splitlines()[0]}")

        # Convert the tools to the OpenAI format so an LLM can use them
        openai_tools = mcp_tools_to_openai(tools.tools)
        print("\nTools in OpenAI format:")
        print(json.dumps(openai_tools, indent=2))

        # Perform a search
        search_tool = "tavily_search"
        result = await session.call_tool(
            search_tool,
            arguments={"query": "What is the Model Context Protocol?", "max_results": 3},
        )

        print(f"\nResults from {search_tool}:")
        for content in result.content:
            if isinstance(content, TextContent):
                print(content.text)


if __name__ == "__main__":
    asyncio.run(main())
