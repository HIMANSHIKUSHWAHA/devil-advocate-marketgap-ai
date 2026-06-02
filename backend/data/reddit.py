import httpx
import os
import base64
from typing import Optional


async def mine_reddit_complaints(topic: str, subreddits: list[str] | None = None) -> list[str]:
    """
    Search Reddit for real customer complaints about a topic/category.
    Falls back to mock data if credentials not set.
    """
    client_id = os.getenv("REDDIT_CLIENT_ID")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET")

    if not client_id or not client_secret:
        return _mock_reddit_complaints(topic)

    # Get OAuth token
    token = await _get_reddit_token(client_id, client_secret)
    if not token:
        return _mock_reddit_complaints(topic)

    headers = {
        "Authorization": f"Bearer {token}",
        "User-Agent": "DevilAdvocateAI/1.0",
    }

    search_subs = subreddits or ["entrepreneur", "startups", "smallbusiness", "business"]
    complaints = []

    async with httpx.AsyncClient() as client:
        for sub in search_subs[:2]:
            resp = await client.get(
                f"https://oauth.reddit.com/r/{sub}/search",
                headers=headers,
                params={
                    "q": f"{topic} problem complaint hate frustrating",
                    "sort": "relevance",
                    "t": "year",
                    "limit": 10,
                },
                timeout=10,
            )
            data = resp.json()
            for post in data.get("data", {}).get("children", []):
                post_data = post.get("data", {})
                title = post_data.get("title", "")
                selftext = post_data.get("selftext", "")
                if title:
                    complaints.append(f"{title}: {selftext[:200]}" if selftext else title)

    return complaints[:8] if complaints else _mock_reddit_complaints(topic)


async def _get_reddit_token(client_id: str, client_secret: str) -> str | None:
    credentials = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "https://www.reddit.com/api/v1/access_token",
            headers={
                "Authorization": f"Basic {credentials}",
                "User-Agent": "DevilAdvocateAI/1.0",
            },
            data={"grant_type": "client_credentials"},
            timeout=10,
        )
        data = resp.json()
        return data.get("access_token")


def _mock_reddit_complaints(topic: str) -> list[str]:
    """
    Returns realistic complaint patterns. Customize per category in production.
    """
    return [
        f"Why does every {topic} tool cost $50/month minimum? It's absurd for what you get.",
        f"I've tried 6 different {topic} solutions and none of them actually solve the core problem.",
        f"The biggest issue with {topic}: onboarding takes forever and you need a PhD to configure it.",
        f"Switched away from the market leader in {topic} — customer support is non-existent.",
        f"Why is there no simple {topic} tool for solo founders? Everything is built for enterprise.",
        f"The pain with {topic} is the integration hell — nothing talks to each other.",
        f"I'd pay good money for a {topic} solution that just works out of the box.",
        f"Market leader in {topic} raised prices 40% this year. Time to switch.",
    ]
