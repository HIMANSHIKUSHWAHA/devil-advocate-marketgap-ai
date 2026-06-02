# Devil's Advocate MarketGap AI

> An adversarial multi-agent AI strategist that stress-tests startup and local business ideas using real market signals, competitor intelligence, customer pain mining, and falsifiable kill criteria.

**"Every other tool tells you why your idea will work. We tell you why it won't — before you find out the hard way."**

---

## What It Does

You enter a business idea. Five specialized AI agents argue about it in real time:

| Agent | Role |
|---|---|
| **Scout** | Maps market size, trends, competitor density, funding signals |
| **Skeptic** | Tries to kill the idea — finds failure modes with evidence |
| **Rival** | Role-plays as the strongest competitor and writes the strategy to crush you |
| **Voice of Customer** | Mines real complaints from reviews, Reddit, G2 to find actual pain |
| **Strategist** | Delivers the final verdict: Go / Pivot / Kill / Test First |

Then the system generates **falsifiable kill criteria** — not a vague score, but specific conditions that, if triggered, mean your idea is dead.

---

## Architecture

```
frontend/          Next.js 14 + Tailwind — real-time debate room UI
backend/
  agents/          5 adversarial agents (Scout, Skeptic, Rival, VoC, Strategist)
  data/            API integrations (Google Places, Yelp, Reddit, Trends)
  models/          Pydantic schemas
```

**Stack:** FastAPI · LangGraph · Anthropic Claude · Next.js · Tailwind · SSE streaming · PostgreSQL

---

## Quickstart

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your API keys
uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

---

## Environment Variables

```env
ANTHROPIC_API_KEY=
GOOGLE_PLACES_API_KEY=
YELP_API_KEY=
REDDIT_CLIENT_ID=
REDDIT_CLIENT_SECRET=
```

---

## Demo Scenarios

| Idea | What the agents surface |
|---|---|
| Matcha dessert cafe in Bellevue | Competitor density map, late-night gap, break-even at 45 orders/day |
| AI invoice tracker for freelancers | Pain pivot: real pain is late payments, not tracking |
| Fitness studio in Capitol Hill | Saturation analysis, differentiation gap, pricing benchmarks |

---

## Kill Criteria (the feature that matters)

Instead of a score, the Strategist outputs falsifiable conditions:

```
Kill this idea if:
1. CAC exceeds $75 after 100 paid ad clicks
2. Fewer than 5% of landing page visitors join the waitlist
3. A major competitor launches the same feature for free
4. Target users say they already solve this with existing tools (>60%)
```

These are specific, testable, and honest — unlike "Market Score: 7.8/10."

---

## License

MIT
