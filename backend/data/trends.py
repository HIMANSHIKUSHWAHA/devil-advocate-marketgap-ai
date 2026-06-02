import httpx
import os
from typing import Optional


async def get_market_trends(keyword: str, category: str) -> dict:
    """
    Fetch market trends via Tavily search (falls back to mock).
    In production, wire to Google Trends API or pytrends.
    """
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return _mock_trend_data(keyword)

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "https://api.tavily.com/search",
            json={
                "api_key": api_key,
                "query": f"{keyword} market trends 2026 growth size",
                "search_depth": "basic",
                "max_results": 5,
            },
            timeout=15,
        )
        data = resp.json()

    snippets = [r.get("content", "") for r in data.get("results", [])]
    return {
        "keyword": keyword,
        "snippets": snippets[:3],
        "trend_direction": _infer_trend(snippets),
    }


async def search_competitor_news(competitor_name: str) -> list[str]:
    """Search for recent news about a competitor — funding, launches, pivots."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return [f"No recent news found for {competitor_name} (add TAVILY_API_KEY for live results)"]

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "https://api.tavily.com/search",
            json={
                "api_key": api_key,
                "query": f"{competitor_name} funding raise product launch 2026",
                "search_depth": "basic",
                "max_results": 3,
            },
            timeout=15,
        )
        data = resp.json()

    return [r.get("content", "") for r in data.get("results", [])]


def _infer_trend(snippets: list[str]) -> str:
    text = " ".join(snippets).lower()
    if any(w in text for w in ["growing", "growth", "surge", "increase", "rising"]):
        return "GROWING"
    elif any(w in text for w in ["declining", "shrinking", "drop", "fall", "decrease"]):
        return "DECLINING"
    return "STABLE"


def _mock_trend_data(keyword: str) -> dict:
    return {
        "keyword": keyword,
        "snippets": [
            f"The {keyword} market is projected to grow at 14.2% CAGR through 2028.",
            f"Consumer demand for {keyword} has increased 34% year-over-year.",
            f"VC investment in {keyword} startups reached $2.1B in 2025.",
        ],
        "trend_direction": "GROWING",
        "note": "Mock data — add TAVILY_API_KEY for live results",
    }
