"""
Market Trends via Tavily Search API — 1,000 free searches/month.
Pulls real-time market signals, funding news, and competitor movements.
"""

import httpx
import os


async def get_market_trends(keyword: str, category: str) -> dict:
    """Fetch market trends using Tavily web search."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return _mock_trend_data(keyword)

    queries = [
        f"{keyword} market size growth trends 2026",
        f"{keyword} {category} startup funding competitors",
    ]

    all_snippets = []

    async with httpx.AsyncClient(timeout=15) as client:
        for query in queries:
            try:
                resp = await client.post(
                    "https://api.tavily.com/search",
                    json={
                        "api_key": api_key,
                        "query": query,
                        "search_depth": "basic",
                        "max_results": 3,
                    },
                )
                data = resp.json()
                for r in data.get("results", []):
                    snippet = r.get("content", "")
                    if snippet:
                        all_snippets.append(snippet[:300])
            except Exception as e:
                print(f"[Tavily] Search failed for '{query}': {e}")

    return {
        "keyword": keyword,
        "snippets": all_snippets[:5],
        "trend_direction": _infer_trend(all_snippets),
    }


async def search_competitor_intel(competitor_name: str) -> list[str]:
    """Search for competitor funding, launches, pivots."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return []

    async with httpx.AsyncClient(timeout=15) as client:
        try:
            resp = await client.post(
                "https://api.tavily.com/search",
                json={
                    "api_key": api_key,
                    "query": f"{competitor_name} funding launch product update 2026",
                    "search_depth": "basic",
                    "max_results": 3,
                },
            )
            data = resp.json()
            return [r.get("content", "")[:200] for r in data.get("results", [])]
        except Exception:
            return []


def _infer_trend(snippets: list[str]) -> str:
    text = " ".join(snippets).lower()
    growth = sum(1 for w in ["growing", "growth", "surge", "increase", "rising", "booming", "expanding"] if w in text)
    decline = sum(1 for w in ["declining", "shrinking", "drop", "fall", "decrease", "slowing", "saturated"] if w in text)

    if growth > decline + 1:
        return "GROWING"
    elif decline > growth + 1:
        return "DECLINING"
    return "STABLE"


def _mock_trend_data(keyword: str) -> dict:
    return {
        "keyword": keyword,
        "snippets": [
            f"The {keyword} market is projected to grow at 14.2% CAGR through 2028, driven by increasing consumer demand and digital adoption.",
            f"Venture capital investment in {keyword}-related startups reached $2.1B in 2025, though growth has slowed from 2024 peaks.",
            f"Key players in the {keyword} space include several well-funded startups alongside established incumbents moving into adjacent markets.",
        ],
        "trend_direction": "GROWING",
        "note": "Mock data — add TAVILY_API_KEY for live search results",
    }
