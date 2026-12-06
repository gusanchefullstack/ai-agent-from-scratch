from fastmcp import FastMCP
from web_search import search_web

mcp = FastMCP("Tavily Web Search")

# Wrap the existing function as an MCP tool. FastMCP builds the tool's name,
# description and input schema from the function's signature and docstring.
mcp.tool(search_web)

if __name__ == "__main__":
    mcp.run()  # stdio transport by default
