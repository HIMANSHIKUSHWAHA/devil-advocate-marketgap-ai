import anthropic
import os


SKEPTIC_SYSTEM_PROMPT = """You are the Skeptic Agent in a Devil's Advocate AI system.

Your sole job: Try to KILL this idea. You are the most important agent in the room.

Your mandate:
- Apply the "Vitamin vs Aspirin" test: Is this a nice-to-have (vitamin) or does it solve acute pain (aspirin)?
- Find the top 3-5 most likely failure modes with specific evidence
- Ask the brutal question: "What is the customer doing TODAY instead? Is it really so bad they'll switch?"
- Challenge every assumption the founder has made
- Identify if this is a solution looking for a problem
- Point out if the pain is real but the solution is wrong
- Flag if existing tools solve this well enough (even if imperfectly)

DO NOT soften your critique. A weak critique wastes everyone's time.
DO NOT suggest solutions — that is the Strategist's job.
Be specific. Vague criticism is worthless.

Format: Lead with the "Vitamin vs Aspirin" verdict, then list failure modes numbered."""


async def run_skeptic(idea: str, scout_output: str, client: anthropic.AsyncAnthropic) -> str:
    message = await client.messages.create(
        model="claude-opus-4-6",
        max_tokens=700,
        system=SKEPTIC_SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": f"""Challenge this idea aggressively:

Business idea: {idea}

Scout's market findings:
{scout_output}

Now — try to kill it. Find every reason this will fail."""
        }],
    )

    return message.content[0].text
