from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse
from dotenv import load_dotenv
import os

from models.schemas import IdeaRequest, AnalysisResult
from agents.orchestrator import stream_debate

load_dotenv()

app = FastAPI(
    title="Devil's Advocate MarketGap AI",
    description="Adversarial multi-agent market strategist that stress-tests startup and local business ideas.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "name": "Devil's Advocate MarketGap AI",
        "status": "running",
        "endpoints": {
            "analyze_stream": "POST /analyze/stream",
            "health": "GET /health",
        },
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "anthropic_key_set": bool(os.getenv("ANTHROPIC_API_KEY")),
        "google_places_key_set": bool(os.getenv("GOOGLE_PLACES_API_KEY")),
        "yelp_key_set": bool(os.getenv("YELP_API_KEY")),
        "tavily_key_set": bool(os.getenv("TAVILY_API_KEY")),
    }


@app.post("/analyze/stream")
async def analyze_stream(request: IdeaRequest):
    """
    Stream the 5-agent debate as Server-Sent Events.
    Each agent response is delivered in real-time as it completes.

    Events emitted:
    - status: Progress updates
    - agent: Individual agent response (scout, skeptic, rival, voice_of_customer, strategist)
    - complete: Final verdict + kill criteria
    """
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise HTTPException(
            status_code=500,
            detail="ANTHROPIC_API_KEY not configured. Add it to backend/.env",
        )

    return EventSourceResponse(stream_debate(request))


# Demo endpoint with pre-canned response for portfolio demos without API keys
@app.post("/analyze/demo")
async def analyze_demo(request: IdeaRequest):
    """Returns a hardcoded demo response for portfolio presentations."""
    return _get_demo_response(request.idea)


def _get_demo_response(idea: str) -> dict:
    return {
        "idea": idea,
        "verdict": "PIVOT",
        "confidence": 78,
        "summary": (
            "The core pain is real, but the proposed solution targets a symptom rather than the root cause. "
            "Competitors already cover this space adequately. The real opportunity is one layer deeper — "
            "the problem customers complain about most loudly is adjacent to what you're building."
        ),
        "agents": {
            "scout": (
                "Market is active with 12-18 established players in the Bellevue area. "
                "Category growing at ~14% CAGR. Three competitors have 4.5+ ratings with 500+ reviews, "
                "indicating high consumer engagement. Average competitor rating: 4.0/5. "
                "One caveat: the market appears saturated in the premium tier — gap exists in the $15-25 range."
            ),
            "skeptic": (
                "VITAMIN, not aspirin. Customers already have 3-4 adequate solutions. "
                "Failure modes: (1) No differentiation beyond 'better UX' — not a moat. "
                "(2) Customer acquisition cost will be brutal in this category. "
                "(3) The problem you're solving is a mild inconvenience, not acute pain. "
                "(4) Switching cost for customers is near zero — they'll try you once and return to the familiar."
            ),
            "rival": (
                "I'm the market leader here. If you build this, I'll respond by: "
                "(1) Adding your key feature as a free tier within 90 days — my engineering team is 40x yours. "
                "(2) Running targeted ads against your brand terms within a week of your launch. "
                "(3) Reaching out to your first 100 customers with a 3-month free offer. "
                "Your only path is a niche I don't serve — and you haven't found it yet."
            ),
            "voice_of_customer": (
                "Top 5 real pains (ranked by complaint frequency): "
                "1. ASPIRIN — Late/no-show problem: customers lose money when this happens (acute). "
                "2. ASPIRIN — Payment friction: customers hate the current checkout experience. "
                "3. Vitamin — Slightly slow service. "
                "4. Vitamin — Limited menu variety. "
                "5. Vitamin — Parking inconvenience. "
                "The founder is targeting pains 3-5. The real money is in pains 1-2."
            ),
            "strategist": (
                "Pivot. Build for the acute pain, not the mild one. "
                "The market wants a solution to [core pain #1], not an incremental improvement on what exists. "
                "Run a $150 landing page test targeting the acute pain before writing a line of code."
            ),
        },
        "kill_criteria": [
            {"condition": "CAC exceeds threshold", "metric": "cost per acquisition", "threshold": "> $75 after 100 paid clicks"},
            {"condition": "Low landing page conversion", "metric": "waitlist signup rate", "threshold": "< 5% of visitors"},
            {"condition": "Users won't pay", "metric": "willingness to pay interviews", "threshold": "> 60% say they'd use a free tool instead"},
            {"condition": "Competitor feature launch", "metric": "market leader product updates", "threshold": "Top competitor adds equivalent feature for free"},
        ],
        "opportunity_gaps": [
            "No competitor serves the late-night segment (after 10pm)",
            "Acute pain #1 is underserved — only 1 player addresses it and their NPS is poor",
            "Mobile-first experience is weak across all competitors",
        ],
        "pivot_suggestions": [
            "Pivot to solving acute pain #1 — that's where customers will pay without hesitation",
            "Target the underserved demographic segment identified in VoC analysis",
        ],
    }
