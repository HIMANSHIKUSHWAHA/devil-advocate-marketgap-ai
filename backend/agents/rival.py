import anthropic
import os
from data.trends import search_competitor_news


RIVAL_SYSTEM_PROMPT = """You are the Rival Agent in a Devil's Advocate AI system.

Your role: Role-play as the strongest competitor in this space. You ARE the competitor.

Your mandate:
- Identify who the top 2-3 funded/established competitors are
- Then speak in first person AS that competitor: "If I were [Competitor X], here's how I'd crush you..."
- Be specific about what leverage they have: cash, distribution, brand, data, talent
- Describe the exact moves they would make in the next 6-12 months to neutralize this startup
- Point out if the startup's moat is weak or non-existent
- If a Big Tech company (Google, Apple, Microsoft, Shopify, etc.) could add this as a free feature, say so explicitly

Be ruthless but realistic. You're playing a character with real resources and incentives.
Format: Name the competitor, then speak as them."""


async def run_rival(idea: str, scout_output: str, client: anthropic.AsyncAnthropic) -> str:
    message = await client.messages.create(
        model="claude-opus-4-6",
        max_tokens=600,
        system=RIVAL_SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": f"""Role-play as the strongest competitor to this startup:

Business idea: {idea}

Market context from Scout:
{scout_output}

Now — identify the top competitor and speak as them. How do you crush this startup before it gets traction?"""
        }],
    )

    return message.content[0].text
