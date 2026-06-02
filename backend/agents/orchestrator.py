"""
ORCHESTRATOR — The Debate Room Engine

Pulls real market data, then feeds it through 5 adversarial agents sequentially.
Each agent builds on the previous agents' findings.
Streams results as SSE events so the frontend shows the debate in real-time.
"""

import asyncio
import json
from typing import AsyncGenerator

from agents.scout import run_scout
from agents.skeptic import run_skeptic
from agents.rival import run_rival
from agents.voice_of_customer import run_voice_of_customer
from agents.strategist import run_strategist
from data.bizdata import search_competitors_free
from data.yelp import search_competitors_yelp, get_reviews_for_pain_mining
from data.trends import get_market_trends
from data.reddit import mine_reddit_complaints
from models.schemas import IdeaRequest


async def stream_debate(request: IdeaRequest) -> AsyncGenerator[str, None]:
    """
    Full debate pipeline:
    1. Gather real market data (competitors, trends, complaints, reviews)
    2. Feed data through 5 agents sequentially
    3. Stream each agent's output as SSE events
    """
    idea = request.idea
    location = request.location
    category = request.category.value

    # ──────────────────────────────────────
    # PHASE 1: Data Collection (parallel)
    # ──────────────────────────────────────
    yield _sse("status", {"agent": "system", "message": "Gathering market intelligence from live sources..."})

    try:
        # Run all data collection in parallel
        competitor_task = _get_competitor_data(idea, location, category)
        trends_task = get_market_trends(idea, category)
        complaints_task = mine_reddit_complaints(idea, category)
        reviews_task = get_reviews_for_pain_mining("mock_id")

        competitors, trends, complaints, reviews = await asyncio.gather(
            competitor_task, trends_task, complaints_task, reviews_task,
            return_exceptions=True,
        )

        # Handle any failures gracefully
        if isinstance(competitors, Exception):
            competitors = {}
        if isinstance(trends, Exception):
            trends = {"trend_direction": "Unknown", "snippets": []}
        if isinstance(complaints, Exception):
            complaints = []
        if isinstance(reviews, Exception):
            reviews = []

    except Exception as e:
        competitors, trends, complaints, reviews = {}, {}, [], []
        yield _sse("status", {"agent": "system", "message": f"Data collection partial: {str(e)[:100]}"})

    # Bundle all market data for agents
    market_data = {
        "competitors": competitors,
        "trends": trends,
        "complaints": complaints,
        "reviews": reviews,
    }

    data_summary = (
        f"Loaded {competitors.get('competitor_count', '?')} competitors, "
        f"{len(complaints)} complaints, "
        f"trend: {trends.get('trend_direction', '?')}"
    )
    yield _sse("status", {"agent": "system", "message": f"Data ready. {data_summary}. Starting debate..."})

    # ──────────────────────────────────────
    # PHASE 2: Agent Debate (sequential)
    # ──────────────────────────────────────

    # --- SCOUT ---
    yield _sse("status", {"agent": "scout", "message": "Scout is mapping the market landscape..."})
    try:
        scout_output = await run_scout(idea, location, category, market_data)
    except Exception as e:
        scout_output = f"Scout encountered an error: {str(e)}"
    yield _sse("agent", {"agent": "scout", "content": scout_output})

    # --- SKEPTIC ---
    yield _sse("status", {"agent": "skeptic", "message": "Skeptic is loading the kill chamber..."})
    try:
        skeptic_output = await run_skeptic(idea, scout_output, market_data)
    except Exception as e:
        skeptic_output = f"Skeptic encountered an error: {str(e)}"
    yield _sse("agent", {"agent": "skeptic", "content": skeptic_output})

    # --- RIVAL + VOICE OF CUSTOMER (parallel — they don't depend on each other) ---
    yield _sse("status", {"agent": "rival", "message": "Rival is suiting up. Voice of Customer is mining complaints..."})
    try:
        rival_task = run_rival(idea, scout_output, market_data)
        voc_task = run_voice_of_customer(idea, category, market_data)
        rival_output, voc_output = await asyncio.gather(rival_task, voc_task)
    except Exception as e:
        rival_output = f"Rival agent error: {str(e)}"
        voc_output = f"Voice of Customer error: {str(e)}"

    yield _sse("agent", {"agent": "rival", "content": rival_output})
    yield _sse("agent", {"agent": "voice_of_customer", "content": voc_output})

    # --- STRATEGIST ---
    yield _sse("status", {"agent": "strategist", "message": "Strategist is weighing all evidence for the final verdict..."})
    try:
        strategist_result = await run_strategist(
            idea, scout_output, skeptic_output, rival_output, voc_output
        )
    except Exception as e:
        strategist_result = {
            "verdict": "TEST_FIRST",
            "confidence": 40,
            "summary": f"Analysis incomplete due to error: {str(e)}",
            "kill_criteria": [],
            "opportunity_gaps": [],
            "pivot_suggestions": [],
            "pivot_to": None,
            "test_experiment": None,
        }

    yield _sse("agent", {
        "agent": "strategist",
        "content": strategist_result.get("summary", ""),
        "data": strategist_result,
    })

    # ──────────────────────────────────────
    # PHASE 3: Final Verdict
    # ──────────────────────────────────────
    yield _sse("complete", {
        "verdict": strategist_result.get("verdict"),
        "confidence": strategist_result.get("confidence"),
        "summary": strategist_result.get("summary"),
        "kill_criteria": strategist_result.get("kill_criteria", []),
        "opportunity_gaps": strategist_result.get("opportunity_gaps", []),
        "pivot_suggestions": strategist_result.get("pivot_suggestions", []),
        "pivot_to": strategist_result.get("pivot_to"),
        "test_experiment": strategist_result.get("test_experiment"),
        "data_sources": {
            "competitors_source": competitors.get("source", "mock"),
            "competitor_count": competitors.get("competitor_count", 0),
            "complaints_count": len(complaints),
            "trend_direction": trends.get("trend_direction", "unknown"),
        },
    })


async def _get_competitor_data(idea: str, location: str | None, category: str) -> dict:
    """Get competitor data — tries free BizData first, Yelp as backup."""
    if location:
        # For local businesses, use BizData (free, location-based)
        data = await search_competitors_free(idea, location)
        if data.get("competitor_count", 0) > 0:
            return data

    # Fallback to Yelp (if key available) or mock
    return await search_competitors_yelp(idea, location or "United States")


def _sse(event_type: str, data: dict) -> str:
    """Format a Server-Sent Event."""
    return f"event: {event_type}\ndata: {json.dumps(data)}\n\n"
