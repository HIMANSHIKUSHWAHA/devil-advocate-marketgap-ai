import anthropic
import os
import json


STRATEGIST_SYSTEM_PROMPT = """You are the Strategist Agent in a Devil's Advocate AI system.

Your role: Synthesize all agent findings and deliver the final verdict. You are the judge.

Your mandate:
1. Weigh evidence from Scout (market), Skeptic (failure modes), Rival (competitive threat), and Voice of Customer (real pain)
2. Deliver ONE of four verdicts: GO / PIVOT / KILL / TEST_FIRST
3. If PIVOT: specify exactly what to pivot TO, with reasoning
4. If TEST_FIRST: specify the exact $500 or less experiment that would validate/kill the idea in 2 weeks
5. Generate 4-5 FALSIFIABLE kill criteria — specific, testable conditions that would prove the thesis is broken

Kill criteria must be specific metrics with thresholds, not vague statements.
BAD: "If the market doesn't respond well"
GOOD: "If CAC exceeds $75 after 100 paid clicks, the unit economics are broken"

Output as JSON with this structure:
{
  "verdict": "GO|PIVOT|KILL|TEST_FIRST",
  "confidence": 0-100,
  "summary": "2-3 sentence verdict explanation",
  "pivot_to": "Description if PIVOT (null otherwise)",
  "test_experiment": "Exact experiment if TEST_FIRST (null otherwise)",
  "kill_criteria": [
    {"condition": "human readable", "metric": "what to measure", "threshold": "specific number/event"},
    ...
  ],
  "opportunity_gaps": ["specific gap 1", "specific gap 2", ...],
  "pivot_suggestions": ["pivot option 1", "pivot option 2"]
}"""


async def run_strategist(
    idea: str,
    scout_output: str,
    skeptic_output: str,
    rival_output: str,
    voc_output: str,
    client: anthropic.AsyncAnthropic,
) -> dict:
    message = await client.messages.create(
        model="claude-opus-4-6",
        max_tokens=900,
        system=STRATEGIST_SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": f"""Synthesize this debate and deliver the verdict:

IDEA: {idea}

SCOUT (market intelligence):
{scout_output}

SKEPTIC (failure modes):
{skeptic_output}

RIVAL (competitive threat):
{rival_output}

VOICE OF CUSTOMER (real pain):
{voc_output}

Now synthesize. What is the verdict? Output valid JSON only."""
        }],
    )

    raw = message.content[0].text.strip()

    # Parse JSON, fallback to structured default if malformed
    try:
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return json.loads(raw.strip())
    except json.JSONDecodeError:
        return {
            "verdict": "TEST_FIRST",
            "confidence": 50,
            "summary": raw[:300],
            "pivot_to": None,
            "test_experiment": "Run a $200 ad test to a landing page and measure conversion before building.",
            "kill_criteria": [
                {"condition": "Landing page conversion below threshold", "metric": "waitlist signup rate", "threshold": "< 5%"},
                {"condition": "CAC too high", "metric": "cost per acquisition", "threshold": "> $75"},
            ],
            "opportunity_gaps": ["Insufficient data to determine gaps"],
            "pivot_suggestions": [],
        }
