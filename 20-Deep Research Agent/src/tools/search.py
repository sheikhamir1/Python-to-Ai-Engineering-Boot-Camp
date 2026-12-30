from typing import List, Dict, Any, Optional, Literal
from tavily import TavilyClient


class TavilySearchTool:
    """Wrapper around Tavily web search for the deep research agent."""

    def __init__(
        self,
        api_key: str,
        max_results: int = 20,
        search_depth: Literal["basic", "advanced", "fast", "ultra-fast"] = "advanced",
        topic: Literal["general", "news", "finance"] = "general",
        time_range: Optional[Literal["day", "week", "month", "year"]] = None,
    ):
        self.client = TavilyClient(api_key=api_key)
        self.max_results = max_results
        self.search_depth = search_depth
        self.topic = topic
        self.time_range = time_range

    def search(
        self,
        query: str,
        search_depth: Optional[Literal["basic", "advanced", "fast", "ultra-fast"]] = None,
        topic: Optional[Literal["general", "news", "finance"]] = None,
        time_range: Optional[Literal["day", "week", "month", "year"]] = None,
    ) -> List[Dict[str, Any]]:
        """Run a single search query and return results with sources."""
        response = self.client.search(
            query=query,
            max_results=self.max_results,
            search_depth=search_depth or self.search_depth,
            topic=topic or self.topic,
            time_range=time_range or self.time_range,
            include_raw_content=True,
        )
        results = response.get("results", [])
        return [
            {
                "title": r.get("title", ""),
                "url": r.get("url", ""),
                "content": r.get("content", ""),
                "raw_content": r.get("raw_content", ""),
            }
            for r in results
        ]

    def search_many(self, queries: List[str]) -> List[Dict[str, Any]]:
        """Run multiple search queries and aggregate results."""
        all_results: List[Dict[str, Any]] = []
        for query in queries:
            results = self.search(query)
            for r in results:
                r["query"] = query
            all_results.extend(results)
        return all_results
