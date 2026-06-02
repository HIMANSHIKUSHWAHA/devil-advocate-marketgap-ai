import anthropic
import os
from data.yelp import get_reviews_for_pain_mining
from data.reddit import mine_reddit_complaints


VOC_SYSTEM_PROMPT = """You are the Voice of Customer Agent in a Devil's Advocate AI system.

Your role: Represent the actual customer. Not the idealized customer — the real one.

Your mandate:
- Surface the top 5 complaints real customers have in this category (from reviews, forums, complaints)
- Distinguish between "aspirin pains" (acute, paying problems) and "vitamin pains" (mild annoyances)
- Identify what the customer ACTUALLY complains about vs. what the founder THINKS they complain about
- Flag if the founder is solving the wrong pain
- Identify any underserved segments or moments in the customer journey

The most important thing: Be specific. Not "customers want better UX" but "customers abandon checkout because the mobile keyboard covers the payment field."

Format: List the top 5 real pains, ranked by severity. Then flag if the founder's proposed solution targets the right pain."""


async def run_voice_of_customer(idea: str, location: str | None, category: str, client: anthropic.AsyncAnthropic) -> str:
    # Mine real complaints
    reddit_complaints = await mine_reddit_complaints(idea)
    yelp_reviews = await get_reviews_for_pain_mining("mock_id")  # Would use real business IDs

    context = f"""
Business idea: {idea}
Category: {category}

Real customer complaints from Reddit:
{chr(10).join(f"- {c}" for c in reddit_complaints[:5])}

Real customer complaints from Yelp reviews:
{chr(10).join(f"- {r}" for r in yelp_reviews[:4])}
"""

    message = await client.messages.create(
        model="claude-opus-4-6",
        max_tokens=650,
        system=VOC_SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": f"""What do real customers actually complain about in this space?

{context}

Analyze these real complaints and determine: Is the founder solving the right pain?"""
        }],
    )

    return message.content[0].text
