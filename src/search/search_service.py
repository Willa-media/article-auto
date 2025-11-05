"""
Search service for gathering information.

Note: This module is designed to work with Claude Code's WebSearch tool.
When running in Claude Code, you'll use the WebSearch tool directly to get search results.
This class provides a structure for organizing and processing those results.
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


@dataclass
class SearchResult:
    """Represents a single search result."""

    title: str
    snippet: str
    url: str
    position: int = 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "title": self.title,
            "snippet": self.snippet,
            "url": self.url,
            "position": self.position,
        }


class SearchService:
    """
    Search service for gathering information.

    This service provides a structure for working with search results.
    When using Claude Code, actual searches are performed via the WebSearch tool.
    """

    def __init__(self, max_results: int = 10):
        """
        Initialize search service.

        Args:
            max_results: Maximum number of results to process
        """
        self.max_results = max_results
        logger.info(f"SearchService initialized with max_results={max_results}")

    def parse_search_results(
        self, search_data: List[Dict[str, Any]]
    ) -> List[SearchResult]:
        """
        Parse raw search data into SearchResult objects.

        Args:
            search_data: Raw search results from WebSearch tool

        Returns:
            List of SearchResult objects
        """
        results = []

        for idx, item in enumerate(search_data[: self.max_results]):
            try:
                result = SearchResult(
                    title=item.get("title", ""),
                    snippet=item.get("snippet", ""),
                    url=item.get("url", ""),
                    position=idx + 1,
                )
                results.append(result)
            except Exception as e:
                logger.warning(f"Failed to parse search result {idx}: {e}")
                continue

        logger.info(f"Parsed {len(results)} search results")
        return results

    def extract_key_information(self, results: List[SearchResult]) -> Dict[str, Any]:
        """
        Extract key information from search results for article generation.

        Args:
            results: List of SearchResult objects

        Returns:
            Dictionary with extracted information
        """
        if not results:
            return {"titles": [], "snippets": [], "sources": [], "summary": ""}

        titles = [r.title for r in results]
        snippets = [r.snippet for r in results]
        sources = [{"title": r.title, "url": r.url} for r in results]

        # Create a summary from top snippets
        top_snippets = snippets[:3]
        summary = " ".join(top_snippets)

        extracted = {
            "titles": titles,
            "snippets": snippets,
            "sources": sources,
            "summary": summary,
            "total_results": len(results),
        }

        logger.info("Extracted key information from search results")
        return extracted

    def format_sources_list(self, results: List[SearchResult]) -> str:
        """
        Format search results as a sources list for articles.

        Args:
            results: List of SearchResult objects

        Returns:
            Formatted HTML sources list
        """
        if not results:
            return ""

        sources_html = "<h3>Sources</h3>\n<ul>\n"

        for result in results[:5]:  # Top 5 sources
            sources_html += f'  <li><a href="{result.url}">{result.title}</a></li>\n'

        sources_html += "</ul>"

        return sources_html


# Example usage documentation
"""
Usage with Claude Code's WebSearch tool:

1. In your workflow, use WebSearch tool to search:
   WebSearch(query="your search query")

2. Parse the results:
   search_service = SearchService(max_results=10)
   parsed_results = search_service.parse_search_results(web_search_data)

3. Extract information for article generation:
   info = search_service.extract_key_information(parsed_results)

4. Use the extracted info in article templates
"""
