from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse
from dotenv import load_dotenv
import os

from models.schemas import IdeaRequest
from agents.orchestrator import stream_debate

load_dotenv()

app = FastAPI(
    title="Devil's Advocate MarketGap AI",
    description="Adversarial multi-agent market strategist that stress-tests startup and local business ideas.",
    version="2.0.0",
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
        "version": "2.0.0",
        "status": "running",
        "stack": "Groq (free) + Gemini Flash (free fallback)",
        "endpoints": {
            "analyze_stream": "POST /analyze/stream",
            "analyze_demo": "POST /analyze/demo",
            "health": "GET /health",
        },
    }


@app.get("/health")
async def health():
    has_llm = bool(os.getenv("GROQ_API_KEY") or os.getenv("GEMINI_API_KEY"))
    return {
        "status": "healthy" if has_llm else "no_llm_key",
        "llm": {
            "groq": bool(os.getenv("GROQ_API_KEY")),
            "gemini": bool(os.getenv("GEMINI_API_KEY")),
        },
        "data_sources": {
            "tavily": bool(os.getenv("TAVILY_API_KEY")),
            "reddit": bool(os.getenv("REDDIT_CLIENT_ID")),
            "yelp": bool(os.getenv("YELP_API_KEY")),
            "bizdata": True,  # always free, no key
            "openstreetmap": True,  # always free, no key
        },
    }


@app.post("/analyze/stream")
async def analyze_stream(request: IdeaRequest):
    """
    Stream the 5-agent adversarial debate as Server-Sent Events.

    Events:
    - status: Progress updates with agent name
    - agent: Individual agent response (scout, skeptic, rival, voice_of_customer, strategist)
    - complete: Final verdict, kill criteria, opportunity gaps
    """
    has_llm = bool(os.getenv("GROQ_API_KEY") or os.getenv("GEMINI_API_KEY"))
    if not has_llm:
        raise HTTPException(
            status_code=500,
            detail="No LLM API key configured. Set GROQ_API_KEY (free) or GEMINI_API_KEY (free) in backend/.env",
        )

    return EventSourceResponse(stream_debate(request))


@app.post("/analyze/demo")
async def analyze_demo(request: IdeaRequest):
    """Hardcoded demo response for portfolio presentations — no API keys needed."""
    return _get_demo_response(request.idea)


def _get_demo_response(idea: str) -> dict:
    return {
        "idea": idea,
        "verdict": "PIVOT",
        "confidence": 74,
        "summary": (
            "The core pain is real, but the proposed solution targets a symptom rather than the root cause. "
            "Competitors already cover this space with adequate solutions. The real opportunity sits one layer "
            "deeper — the pain customers complain about most is adjacent to what you're building."
        ),
        "agents": {
            "scout": (
                "**MARKET SIZE**\n"
                "TAM for this category is estimated at $4.2B globally. SAM narrows to ~$800M for the target geography and segment. "
                "Realistic SOM in Year 1: $2-5M (0.3-0.6% capture) — and that's optimistic.\n\n"
                "**COMPETITOR LANDSCAPE**\n"
                "12-18 established players identified. Top 3 competitors average 4.3/5 stars with 500+ reviews each — "
                "strong incumbent lock-in. Market saturation: MEDIUM-HIGH in the premium tier. Gap exists in the $15-25 range.\n\n"
                "**TREND SIGNALS**\n"
                "Category growing at ~14% CAGR. VC investment reached $2.1B in 2025. However, growth is decelerating from "
                "2024 peaks — the easy money phase is over.\n\n"
                "**COUNTER-SIGNAL**\n"
                "Three of the top competitors launched in the last 18 months with $5M+ funding each. The market may be approaching "
                "oversaturation — you could be entering just as the window closes.\n\n"
                "**SCOUT VERDICT**: Market is real but competitive. Window is narrowing. Needs sharp differentiation or a niche play."
            ),
            "skeptic": (
                "**VITAMIN vs ASPIRIN VERDICT**: VITAMIN\n"
                "This is a nice-to-have improvement, not a must-have solution. Customers have 3-4 adequate alternatives today "
                "and none of them are losing sleep over the problem you're solving.\n\n"
                "**FAILURE MODE #1: No Switching Trigger**\n"
                "The current solutions aren't great, but they're good enough. Switching cost (learning new tool, migrating data, "
                "changing habits) exceeds the marginal improvement you're offering. You're 10% better, not 10x better.\n\n"
                "**FAILURE MODE #2: CAC Death Spiral**\n"
                "In this category, CAC typically runs $60-120. At your price point, you need 8+ months of retention to break even "
                "on acquisition. Churn in this category averages 5-7% monthly. Do the math — it's a slow bleed.\n\n"
                "**FAILURE MODE #3: Feature, Not Product**\n"
                "What you're building could be a checkbox feature inside any established player's product. It doesn't justify "
                "a standalone subscription.\n\n"
                "**THE HARDEST QUESTION**\n"
                "If your target customer gets a push notification about your product and one from Netflix at the same time, "
                "which one do they open? If it's Netflix, your problem isn't painful enough.\n\n"
                "**SURVIVABILITY RATING**: 4/10"
            ),
            "rival": (
                "**THE THREAT: [Market Leader — $25M funded, 400K users]**\n\n"
                "Speaking as the competitor CEO:\n\n"
                "\"We noticed your Product Hunt launch. Here's what happens next:\n\n"
                "Month 1-2: My product team already has your core feature on the roadmap. It's a 2-sprint build for us. "
                "We ship it as a free add-on inside our existing $29/mo plan.\n\n"
                "Month 3-4: I run retargeting ads on your brand keywords. My CAC on these campaigns is $12 because I have "
                "brand trust. Yours is $80+ because nobody knows who you are.\n\n"
                "Month 5-6: I reach out to your first 200 customers directly and offer them a 6-month free migration. "
                "My team of 200 engineers vs your team of 2. This isn't a fair fight.\"\n\n"
                "**THE SNEAKY THREAT**: Google could add this as a free feature in Workspace. "
                "They've done it before with 6 other tools in this category.\n\n"
                "**YOUR ONLY SURVIVAL PATH**\n"
                "The late-night / after-hours segment. We don't serve it because it's too small for our business model. "
                "If you can own that niche before we notice, you might survive long enough to expand."
            ),
            "voice_of_customer": (
                "**TOP 5 REAL PAINS** (ranked by severity):\n\n"
                "1. **TIER 1 — Payment Collection / Late Payments**: Customers actively lose money. "
                "They search desperately for solutions. \"I'm owed $4,200 and the client is ghosting me.\" This is hair-on-fire.\n\n"
                "2. **TIER 1 — Awkward Follow-Up Problem**: Customers hate the emotional labor of chasing payments. "
                "\"I feel like a debt collector instead of a professional.\"\n\n"
                "3. **TIER 2 — Pricing Confusion**: Customers struggle with what to charge. Persistent ache, not acute.\n\n"
                "4. **TIER 3 — Slow Interface / Bad UX**: Mild annoyance. Won't switch products for this alone.\n\n"
                "5. **TIER 3 — Limited Integrations**: Noticed occasionally. Not worth paying to solve.\n\n"
                "**FOUNDER ALIGNMENT**: MISALIGNED\n"
                "The founder is building for Pains 4-5 (UX/integrations). The money is in Pains 1-2 (payment collection). "
                "Completely different product.\n\n"
                "**HIDDEN OPPORTUNITY**\n"
                "An AI-powered payment collection assistant that sends escalating polite reminders, predicts late-payment risk, "
                "and offers optional same-day factoring. No one serves this well.\n\n"
                "**WILLINGNESS TO PAY**: HIGH for Pains 1-2 (customers losing real money). LOW for Pains 4-5."
            ),
            "strategist": (
                "Pivot to the acute pain. The market validated that this category has demand, but you're solving the wrong layer. "
                "Voice of Customer found that 2 Tier-1 pains are underserved while you're targeting Tier-3 annoyances. "
                "Redirect to payment collection — that's where customers open wallets without hesitation."
            ),
        },
        "kill_criteria": [
            {"condition": "Customer acquisition cost unsustainable", "metric": "CAC after $500 ad spend", "threshold": "> $75 per signup"},
            {"condition": "Landing page conversion too low", "metric": "email waitlist signup rate", "threshold": "< 5% of 200+ visitors"},
            {"condition": "Users prefer existing solutions", "metric": "customer interview responses", "threshold": "> 60% say current tool is good enough"},
            {"condition": "Competitor neutralizes differentiation", "metric": "top competitor product updates", "threshold": "Ships equivalent feature for free within 6 months"},
            {"condition": "No willingness to pay", "metric": "pricing page engagement", "threshold": "< 2% click 'Buy' after seeing price"},
        ],
        "opportunity_gaps": [
            "Payment collection / late-payment problem is Tier 1 pain with no strong solution",
            "Late-night / after-hours segment completely underserved by incumbents",
            "Mobile-first experience is weak across all competitors (desktop-only mindset)",
        ],
        "pivot_suggestions": [
            "AI payment collection assistant — escalating polite reminders + late-payment prediction",
            "Niche play: serve the underserved segment that incumbents ignore (too small for them, perfect for you)",
            "Go mobile-first where every competitor is weakest",
        ],
        "pivot_to": "Build an AI payment collection assistant: auto-sends escalating polite reminders, predicts which invoices will be late, offers optional same-day factoring. Customers losing real money will pay immediately.",
        "data_sources": {
            "competitors_source": "demo",
            "competitor_count": 14,
            "complaints_count": 10,
            "trend_direction": "GROWING",
        },
    }
