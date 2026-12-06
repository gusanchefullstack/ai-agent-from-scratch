import os

from dotenv import load_dotenv
from tavily import TavilyClient  # type: ignore[import-untyped]

load_dotenv()

tavily_client = TavilyClient(os.getenv("TAVILY_API_KEY"))

def search_web(
    query: str, 
    max_results: int = 2,
    topic: str = "general",
    time_range: str | None = None
    ) -> list | str:
    """Search the web using tavily"""
    try:
        response = tavily_client.search(
            query,
            max_results=max_results,
            topic = topic,
            time_range = time_range
        )
        return response.get("results")
    except Exception as e:
        return f"Error: Search failed - {e}"
