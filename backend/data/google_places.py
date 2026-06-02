import httpx
import os
from typing import Optional


GOOGLE_PLACES_BASE = "https://maps.googleapis.com/maps/api/place"


async def search_nearby_competitors(
    query: str,
    location: str,
    radius_meters: int = 5000,
) -> dict:
    """Search for nearby competitors using Google Places API."""
    api_key = os.getenv("GOOGLE_PLACES_API_KEY")
    if not api_key:
        return _mock_competitor_data(query, location)

    # First geocode the location
    geo_url = f"https://maps.googleapis.com/maps/api/geocode/json"
    async with httpx.AsyncClient() as client:
        geo_resp = await client.get(geo_url, params={"address": location, "key": api_key})
        geo_data = geo_resp.json()

        if not geo_data.get("results"):
            return _mock_competitor_data(query, location)

        coords = geo_data["results"][0]["geometry"]["location"]
        lat, lng = coords["lat"], coords["lng"]

        # Search nearby
        nearby_url = f"{GOOGLE_PLACES_BASE}/nearbysearch/json"
        resp = await client.get(nearby_url, params={
            "location": f"{lat},{lng}",
            "radius": radius_meters,
            "keyword": query,
            "key": api_key,
        })
        data = resp.json()

    competitors = []
    for place in data.get("results", [])[:10]:
        competitors.append({
            "name": place.get("name"),
            "rating": place.get("rating"),
            "review_count": place.get("user_ratings_total"),
            "price_level": place.get("price_level"),
            "vicinity": place.get("vicinity"),
            "open_now": place.get("opening_hours", {}).get("open_now"),
        })

    return {
        "location": location,
        "competitor_count": len(competitors),
        "competitors": competitors,
        "avg_rating": sum(c["rating"] or 0 for c in competitors) / max(len(competitors), 1),
    }


def _mock_competitor_data(query: str, location: str) -> dict:
    """Return realistic mock data when API key is not available."""
    return {
        "location": location or "Unknown",
        "competitor_count": 12,
        "competitors": [
            {"name": "Competitor A", "rating": 4.2, "review_count": 340, "price_level": 2, "vicinity": f"Downtown {location}"},
            {"name": "Competitor B", "rating": 3.8, "review_count": 180, "price_level": 2, "vicinity": f"North {location}"},
            {"name": "Competitor C", "rating": 4.5, "review_count": 620, "price_level": 3, "vicinity": f"East {location}"},
            {"name": "Competitor D", "rating": 3.5, "review_count": 95, "price_level": 1, "vicinity": f"West {location}"},
        ],
        "avg_rating": 4.0,
        "note": "Mock data — add GOOGLE_PLACES_API_KEY for live results",
    }
