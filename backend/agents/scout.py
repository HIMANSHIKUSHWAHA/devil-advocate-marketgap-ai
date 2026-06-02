import anthropic
import os
from data.google_places import search_nearby_competitors
from data.yelp import search_competitors_yelp
from data.trends import get_market_trends


SCOUT_SYSTEM_PROMPT = """You are the Scout Agent in a Devil's Advocate AI system.

Your role: Gather and report FACTUAL market intelligence. You are the realist in the room.

Your mandate:
- Report market size, growth trends, and competitor density
- Identify who already operates in this space and how strong they are
- Surface funding signals and momentum indicators
- Find the best-case scenario, but do not inflate it
- Always cite at least ONE reason the market might be smaller than it seems

Output format: Be direct and data-focused. Lead with numbers. 3-4 paragraphs max.
Do NOT be a cheerleader. Report what is real."""


async def run_scout(idea: str, location: str | None, category: str, client: anthropic.AsyncAnthropic) -> str:
    # Gather real data
    market_data = await get_market_trends(idea, category)
    competitor_data = {}

    if location:
        competitor_data = await search_nearby_competitors(idea, location)
    else:
        competitor_data = await search_competitors_yelp(idea, location or "United States")

    context = f"""
Business idea: {idea}
Location: {location or "Online/National"}
Category: {category}

Market trend data:
- Trend direction: {market_data.get('trend_direction')}
- Snippets: {chr(10).join(market_data.get('snippets', [])[:2])}

Competitor data:
- Competitors found: {competitor_data.get('competitor_count', competitor_data.get('total_found', 'N/A'))}
- Market saturation: {competitor_data.get('market_saturation', 'Unknown')}
- Sample competitors: {[c.get('name') for c in competitor_data.get('competitors', competitor_data.get('businesses', []))[:3]]}
"""

    message = await client.messages.create(
        model="claude-opus-4-6",
        max_tokens=600,
        system=SCOUT_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Analyze this market:\n{context}"}],
    )

    return message.content[0].text
