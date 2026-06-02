import httpx
import os
from typing import Optional


YELP_BASE = "https://api.yelp.com/v3"


async def search_competitors_yelp(term: str, location: str, limit: int = 10) -> dict:
    """Search Yelp for competitors and extract review pain points."""
    api_key = os.getenv("YELP_API_KEY")
    if not api_key:
        return _mock_yelp_data(term, location)

    headers = {"Authorization": f"Bearer {api_key}"}
    params = {"term": term, "location": location, "limit": limit, "sort_by": "rating"}

    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{YELP_BASE}/businesses/search", headers=headers, params=params)
        data = resp.json()

    businesses = []
    for biz in data.get("businesses", []):
        businesses.append({
            "name": biz.get("name"),
            "rating": biz.get("rating"),
            "review_count": biz.get("review_count"),
            "price": biz.get("price"),
            "categories": [c["title"] for c in biz.get("categories", [])],
            "is_closed": biz.get("is_closed"),
        })

    return {
        "total_found": data.get("total", len(businesses)),
        "businesses": businesses,
        "market_saturation": _calculate_saturation(businesses),
    }


async def get_reviews_for_pain_mining(business_id: str) -> list[str]:
    """Fetch reviews to mine for customer pain points."""
    api_key = os.getenv("YELP_API_KEY")
    if not api_key:
        return _mock_review_complaints()

    headers = {"Authorization": f"Bearer {api_key}"}
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{YELP_BASE}/businesses/{business_id}/reviews", headers=headers)
        data = resp.json()

    return [r["text"] for r in data.get("reviews", [])]


def _calculate_saturation(businesses: list) -> str:
    count = len(businesses)
    if count > 15:
        return "HIGH"
    elif count > 7:
        return "MEDIUM"
    return "LOW"


def _mock_review_complaints() -> list[str]:
    return [
        "The service is incredibly slow, waited 40 minutes for a simple order.",
        "No late-night options, closes at 8pm which doesn't work for after-dinner crowds.",
        "Overpriced for the portion sizes, not worth the premium.",
        "No seating, always packed, need a reservation just to get a table.",
        "Inconsistent quality — great one visit, terrible the next.",
        "No vegan options at all, very limiting for our group.",
        "Cash only, very inconvenient in 2026.",
        "The parking situation is a nightmare, lost customers for sure.",
    ]


def _mock_yelp_data(term: str, location: str) -> dict:
    return {
        "total_found": 18,
        "businesses": [
            {"name": "Top Spot", "rating": 4.5, "review_count": 892, "price": "$$", "categories": [term]},
            {"name": "Local Favorite", "rating": 4.1, "review_count": 445, "price": "$", "categories": [term]},
            {"name": "The Chain Location", "rating": 3.7, "review_count": 1240, "price": "$", "categories": [term]},
            {"name": "Hidden Gem", "rating": 4.8, "review_count": 210, "price": "$$$", "categories": [term]},
        ],
        "market_saturation": "MEDIUM",
        "note": "Mock data — add YELP_API_KEY for live results",
    }
