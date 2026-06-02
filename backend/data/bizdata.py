"""
BizData API — Free competitor location data built on OpenStreetMap.
No API key required. No billing. Completely free.
"""

import httpx

BIZDATA_BASE = "https://api.bizdata.dev/v1"


async def search_competitors_free(query: str, location: str, radius_km: int = 5) -> dict:
    """
    Search for nearby competitors using BizData (free, no key needed).
    Falls back to Overpass API (OpenStreetMap) if BizData is down.
    """
    try:
        return await _bizdata_search(query, location, radius_km)
    except Exception as e:
        print(f"[BizData] Failed: {e}, trying Overpass fallback")
        try:
            return await _overpass_search(query, location, radius_km)
        except Exception as e2:
            print(f"[Overpass] Failed: {e2}, using mock data")
            return _mock_competitor_data(query, location)


async def _bizdata_search(query: str, location: str, radius_km: int) -> dict:
    """Search BizData API — free, no key."""
    async with httpx.AsyncClient(timeout=15) as client:
        # First geocode the location using Nominatim (free)
        geo = await _geocode_free(location, client)
        if not geo:
            return _mock_competitor_data(query, location)

        lat, lon = geo

        resp = await client.get(
            f"{BIZDATA_BASE}/search",
            params={
                "q": query,
                "lat": lat,
                "lon": lon,
                "radius": radius_km * 1000,  # meters
                "limit": 15,
            },
        )

        if resp.status_code != 200:
            raise Exception(f"BizData returned {resp.status_code}")

        data = resp.json()
        results = data.get("results", [])

        competitors = []
        for r in results[:10]:
            competitors.append({
                "name": r.get("name", "Unknown"),
                "rating": r.get("rating"),
                "review_count": r.get("review_count"),
                "address": r.get("address", ""),
                "phone": r.get("phone"),
                "website": r.get("website"),
                "opening_hours": r.get("opening_hours"),
                "categories": r.get("categories", []),
            })

        return {
            "location": location,
            "competitor_count": len(competitors),
            "competitors": competitors,
            "avg_rating": _safe_avg([c["rating"] for c in competitors if c["rating"]]),
            "market_saturation": _saturation_level(len(competitors)),
            "source": "bizdata",
        }


async def _overpass_search(query: str, location: str, radius_km: int) -> dict:
    """Fallback: query OpenStreetMap Overpass API directly (free)."""
    async with httpx.AsyncClient(timeout=20) as client:
        geo = await _geocode_free(location, client)
        if not geo:
            return _mock_competitor_data(query, location)

        lat, lon = geo

        # Map common business types to OSM tags
        osm_tags = _query_to_osm_tags(query)

        overpass_query = f"""
        [out:json][timeout:15];
        (
          node{osm_tags}(around:{radius_km * 1000},{lat},{lon});
          way{osm_tags}(around:{radius_km * 1000},{lat},{lon});
        );
        out center 15;
        """

        resp = await client.post(
            "https://overpass-api.de/api/interpreter",
            data={"data": overpass_query},
        )

        data = resp.json()
        elements = data.get("elements", [])

        competitors = []
        for el in elements[:10]:
            tags = el.get("tags", {})
            competitors.append({
                "name": tags.get("name", "Unnamed"),
                "rating": None,
                "review_count": None,
                "address": tags.get("addr:street", ""),
                "phone": tags.get("phone"),
                "website": tags.get("website"),
                "opening_hours": tags.get("opening_hours"),
                "categories": [tags.get("cuisine", tags.get("shop", tags.get("amenity", "")))],
            })

        return {
            "location": location,
            "competitor_count": len(competitors),
            "competitors": competitors,
            "avg_rating": None,
            "market_saturation": _saturation_level(len(competitors)),
            "source": "openstreetmap",
        }


async def _geocode_free(location: str, client: httpx.AsyncClient) -> tuple[float, float] | None:
    """Free geocoding via Nominatim (OpenStreetMap). No key needed."""
    resp = await client.get(
        "https://nominatim.openstreetmap.org/search",
        params={"q": location, "format": "json", "limit": 1},
        headers={"User-Agent": "DevilAdvocateAI/1.0"},
    )
    data = resp.json()
    if data:
        return float(data[0]["lat"]), float(data[0]["lon"])
    return None


def _query_to_osm_tags(query: str) -> str:
    """Map business queries to OSM tags."""
    q = query.lower()
    if any(w in q for w in ["cafe", "coffee", "matcha", "tea"]):
        return '["amenity"="cafe"]'
    elif any(w in q for w in ["restaurant", "food", "dine", "kitchen"]):
        return '["amenity"="restaurant"]'
    elif any(w in q for w in ["gym", "fitness", "yoga", "pilates"]):
        return '["leisure"="fitness_centre"]'
    elif any(w in q for w in ["bar", "pub", "drink"]):
        return '["amenity"="bar"]'
    elif any(w in q for w in ["bakery", "dessert", "cake"]):
        return '["shop"="bakery"]'
    elif any(w in q for w in ["salon", "barber", "beauty"]):
        return '["shop"="beauty"]'
    else:
        return '["shop"]'


def _saturation_level(count: int) -> str:
    if count >= 12:
        return "HIGH"
    elif count >= 6:
        return "MEDIUM"
    elif count >= 2:
        return "LOW"
    return "VERY_LOW"


def _safe_avg(values: list) -> float | None:
    valid = [v for v in values if v is not None]
    return round(sum(valid) / len(valid), 2) if valid else None


def _mock_competitor_data(query: str, location: str) -> dict:
    return {
        "location": location or "Unknown",
        "competitor_count": 9,
        "competitors": [
            {"name": "Market Leader", "rating": 4.4, "review_count": 580, "address": f"Downtown {location}", "categories": [query]},
            {"name": "Popular Choice", "rating": 4.1, "review_count": 320, "address": f"Midtown {location}", "categories": [query]},
            {"name": "Budget Option", "rating": 3.6, "review_count": 190, "address": f"North {location}", "categories": [query]},
            {"name": "New Entrant", "rating": 4.7, "review_count": 45, "address": f"East {location}", "categories": [query]},
            {"name": "Chain Location", "rating": 3.9, "review_count": 890, "address": f"West {location}", "categories": [query]},
        ],
        "avg_rating": 4.14,
        "market_saturation": "MEDIUM",
        "source": "mock",
        "note": "Using mock data — live data loads when BizData/Overpass are reachable",
    }
