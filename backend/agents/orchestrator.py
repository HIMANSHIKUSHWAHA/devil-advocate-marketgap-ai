import asyncio
import anthropic
import os
from typing import AsyncGenerator
import json

from agents.scout import run_scout
from agents.skeptic import run_skeptic
from agents.rival import run_rival
from agents.voice_of_customer import run_voice_of_customer
from agents.strategist import run_strategist
from models.schemas import IdeaRequest, AgentMessage


async def stream_debate(request: IdeaRequest) -> AsyncGenerator[str, None]:
    """
    Orchestrates the full 5-agent debate, yielding SSE events as each agent speaks.
    """
    client = anthropic.AsyncAnthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    idea = request.idea
    location = request.location
    category = request.category.value

    # --- Scout ---
    yield _sse_event("status", {"message": "Scout is mapping the market..."})
    try:
        scout_output = await run_scout(idea, location, category, client)
    except Exception as e:
        scout_output = f"Scout encountered an error: {str(e)}"

    yield _sse_event("agent", {
        "agent": "scout",
        "content": scout_output,
    })

    # --- Skeptic ---
    yield _sse_event("status", {"message": "Skeptic is loading the kill chamber..."})
    try:
        skeptic_output = await run_skeptic(idea, scout_output, client)
    except Exception as e:
        skeptic_output = f"Skeptic encountered an error: {str(e)}"

    yield _sse_event("agent", {
        "agent": "skeptic",
        "content": skeptic_output,
    })

    # --- Rival + Voice of Customer (run in parallel) ---
    yield _sse_event("status", {"message": "Rival is strategizing. Voice of Customer is mining complaints..."})
    try:
        rival_task = run_rival(idea, scout_output, client)
        voc_task = run_voice_of_customer(idea, location, category, client)
        rival_output, voc_output = await asyncio.gather(rival_task, voc_task)
    except Exception as e:
        rival_output = f"Rival agent error: {str(e)}"
        voc_output = f"VoC agent error: {str(e)}"

    yield _sse_event("agent", {
        "agent": "rival",
        "content": rival_output,
    })

    yield _sse_event("agent", {
        "agent": "voice_of_customer",
        "content": voc_output,
    })

    # --- Strategist ---
    yield _sse_event("status", {"message": "Strategist is deliberating the verdict..."})
    try:
        strategist_result = await run_strategist(
            idea, scout_output, skeptic_output, rival_output, voc_output, client
        )
    except Exception as e:
        strategist_result = {
            "verdict": "TEST_FIRST",
            "confidence": 50,
            "summary": f"Strategist error: {str(e)}",
            "kill_criteria": [],
            "opportunity_gaps": [],
            "pivot_suggestions": [],
        }

    yield _sse_event("agent", {
        "agent": "strategist",
        "content": strategist_result.get("summary", ""),
        "data": strategist_result,
    })

    yield _sse_event("complete", {
        "verdict": strategist_result.get("verdict"),
        "confidence": strategist_result.get("confidence"),
        "kill_criteria": strategist_result.get("kill_criteria", []),
        "opportunity_gaps": strategist_result.get("opportunity_gaps", []),
        "pivot_suggestions": strategist_result.get("pivot_suggestions", []),
    })


def _sse_event(event_type: str, data: dict) -> str:
    return f"event: {event_type}\ndata: {json.dumps(data)}\n\n"
