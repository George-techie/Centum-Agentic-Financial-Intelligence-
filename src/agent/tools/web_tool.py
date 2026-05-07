"""
Web Search Tool — live market data and news via Tavily
"""
from __future__ import annotations
import logging
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.tools import Tool
from src.config.settings import TAVILY_API_KEY

logger = logging.getLogger(__name__)

import os
os.environ["TAVILY_API_KEY"] = TAVILY_API_KEY


def web_search(query: str) -> str:
    """Search the web for current Centum news, NSE data, or market context."""
    try:
        searcher = TavilySearchResults(max_results=4)
        results  = searcher.invoke(query)
        if not results:
            return "No web results found."
        parts = []
        for r in results:
            parts.append(f"Source: {r.get('url','')}\n{r.get('content','')}")
        return "\n\n---\n\n".join(parts)
    except Exception as e:
        logger.error(f"Web search error: {e}")
        return f"Web search failed: {e}"


web_tool = Tool(
    name="web_search_tool",
    func=web_search,
    description=(
        "Search the internet for real-time information about Centum Investments, "
        "NSE stock price (CTUM), recent news, analyst reports, or East African "
        "market conditions. Use when the question requires current data beyond "
        "the indexed documents. Input: a concise search query string."
    ),
)
