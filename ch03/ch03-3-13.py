import os

from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

tavily_client = TavilyClient(os.getenv("TAVILY_API_KEY"))

def search_web(
    query: str, 
    max_results: int = 2,
    topic: str = "general",
    time_range: str | None = None
    ) -> list | str:
    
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


answer = search_web("Current president of Colombia")
print(answer)