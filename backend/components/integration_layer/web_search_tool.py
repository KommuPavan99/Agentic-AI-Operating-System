
import os
from pathlib import Path

from dotenv import load_dotenv
from tavily import TavilyClient

from backend.components.integration_layer.base_tool import BaseTool


# Load .env from the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[3]
ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(dotenv_path=ENV_FILE)


class WebSearchTool(BaseTool):

    def __init__(self):

        super().__init__(
            name="web_search",
            description=(
                "Searches the internet and returns relevant "
                "webpage titles, URLs, and content snippets."
            )
        )

        self.api_key = os.getenv("TAVILY_API_KEY", "").strip()

        if not self.api_key:
            raise ValueError(
                "TAVILY_API_KEY is missing. "
                "Please configure it in the project root .env file."
            )

        self.client = TavilyClient(api_key=self.api_key)

    def execute(self, arguments: dict):

        query = arguments.get("query")

        if not isinstance(query, str) or not query.strip():
            raise ValueError("A valid search query is required.")

        query = query.strip()

        if len(query) > 500:
            raise ValueError(
                "Search query must not exceed 500 characters."
            )

        max_results = arguments.get("max_results", 5)

        if (
            isinstance(max_results, bool)
            or not isinstance(max_results, int)
            or not 1 <= max_results <= 10
        ):
            raise ValueError(
                "max_results must be an integer between 1 and 10."
            )

        try:

            response = self.client.search(
                query=query,
                max_results=max_results,
                search_depth="basic",
                include_answer=False
            )

            results = []

            for item in response.get("results", []):

                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "content": item.get("content", ""),
                    "score": item.get("score")
                })

            return {
                "query": query,
                "total_results": len(results),
                "results": results
            }

        except Exception as error:

            raise RuntimeError(
                f"Web search failed: {str(error)}"
            ) from error
