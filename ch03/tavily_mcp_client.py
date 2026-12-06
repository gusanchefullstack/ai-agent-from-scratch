import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import TextContent, Tool
from tool_definition import format_tool_definition

# Launch our own FastMCP server (tavily_mcp_server.py) with the same Python interpreter.
# The server loads TAVILY_API_KEY from .env itself, via web_search.py.
server_path = Path(__file__).resolve().parent / "tavily_mcp_server.py"

server_params = StdioServerParameters(
    command=sys.executable,
    args=[str(server_path)],
)


def mcp_tools_to_openai(tools: list[Tool]) -> list[dict]:
    """Convert MCP tool definitions into the OpenAI function-calling format."""
    return [
        format_tool_definition(tool.name, tool.description or "", tool.inputSchema)
        for tool in tools
    ]


async def main():
    # Both context managers shut down the session and the server subprocess on exit,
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
            print(f"  - {tool.name}: {tool.description}")

        # Convert the tools to the OpenAI format so an LLM can use them
        openai_tools = mcp_tools_to_openai(tools.tools)
        print("\nTools in OpenAI format:")
        print(json.dumps(openai_tools, indent=2))

        # Perform a search
        result = await session.call_tool(
            "search_web",
            arguments={"query": "Who is the current (today 2026-12) president of Colombia", "max_results": 3},
        )

        print("\nResults from search_web:")
        for content in result.content:
            if isinstance(content, TextContent):
                print(content.text)


if __name__ == "__main__":
    asyncio.run(main())
