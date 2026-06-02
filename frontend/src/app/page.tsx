'use client'

import { useState, useCallback } from 'react'
import IdeaInput from '@/components/IdeaInput'
import AgentCard from '@/components/AgentCard'
import KillCriteria from '@/components/KillCriteria'
import FinalVerdict from '@/components/FinalVerdict'
import DataSources from '@/components/DebateRoom'
import { RotateCcw } from 'lucide-react'

type AgentKey = 'scout' | 'skeptic' | 'rival' | 'voice_of_customer' | 'strategist'

const AGENT_ORDER: AgentKey[] = ['scout', 'skeptic', 'rival', 'voice_of_customer', 'strategist']

interface DebateState {
  status: 'idle' | 'running' | 'complete' | 'error'
  activeAgent: AgentKey | null
  agents: Partial<Record<AgentKey, string>>
  verdict: {
    verdict: string
    confidence: number
    summary: string
    kill_criteria: any[]
    opportunity_gaps: string[]
    pivot_suggestions: string[]
    pivot_to?: string | null
    test_experiment?: string | null
    data_sources?: any
  } | null
  error: string | null
  statusMessage: string
}

const INITIAL_STATE: DebateState = {
  status: 'idle',
  activeAgent: null,
  agents: {},
  verdict: null,
  error: null,
  statusMessage: '',
}

export default function Home() {
  const [state, setState] = useState<DebateState>(INITIAL_STATE)

  const runAnalysis = useCallback(async (data: { idea: string; location: string; category: string }) => {
    setState({ ...INITIAL_STATE, status: 'running', activeAgent: 'scout', statusMessage: 'Gathering market intelligence from live sources...' })

    try {
      const response = await fetch('/api/backend/analyze/stream', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          idea: data.idea,
          location: data.location || null,
          category: data.category,
        }),
      })

      if (!response.ok) {
        // Fallback to demo endpoint
        const demoResp = await fetch('/api/backend/analyze/demo', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ idea: data.idea, location: data.location || null, category: data.category }),
        })

        if (!demoResp.ok) {
          await runMockDebate(data.idea)
          return
        }

        const demoData = await demoResp.json()
        loadDemoData(demoData)
        return
      }

      // Parse SSE stream
      const reader = response.body?.getReader()
      const decoder = new TextDecoder()
      if (!reader) return

      let buffer = ''
      let currentEventType = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          if (line.startsWith('event: ')) {
            currentEventType = line.slice(7).trim()
          } else if (line.startsWith('data: ')) {
            try {
              const payload = JSON.parse(line.slice(6))
              handleSSEEvent(currentEventType, payload)
            } catch { /* skip malformed */ }
          }
        }
      }
    } catch (err) {
      // Backend unavailable — run rich mock debate
      await runMockDebate(data.idea)
    }
  }, [])

  const handleSSEEvent = (eventType: string, payload: any) => {
    if (eventType === 'status') {
      const nextAgent = payload.agent as AgentKey
      setState(prev => ({
        ...prev,
        statusMessage: payload.message,
        activeAgent: AGENT_ORDER.includes(nextAgent) ? nextAgent : prev.activeAgent,
      }))
    } else if (eventType === 'agent') {
      const agent = payload.agent as AgentKey
      const nextIdx = AGENT_ORDER.indexOf(agent) + 1
      setState(prev => ({
        ...prev,
        activeAgent: nextIdx < AGENT_ORDER.length ? AGENT_ORDER[nextIdx] : null,
        agents: { ...prev.agents, [agent]: payload.content },
      }))
    } else if (eventType === 'complete') {
      setState(prev => ({
        ...prev,
        status: 'complete',
        activeAgent: null,
        statusMessage: 'Debate complete.',
        verdict: payload,
      }))
    }
  }

  const loadDemoData = (data: any) => {
    setState(prev => ({
      ...prev,
      status: 'complete',
      activeAgent: null,
      agents: data.agents || {},
      verdict: {
        verdict: data.verdict,
        confidence: data.confidence,
        summary: data.summary,
        kill_criteria: data.kill_criteria || [],
        opportunity_gaps: data.opportunity_gaps || [],
        pivot_suggestions: data.pivot_suggestions || [],
        pivot_to: data.pivot_to,
        test_experiment: data.test_experiment,
        data_sources: data.data_sources,
      },
    }))
  }

  const runMockDebate = async (idea: string) => {
    const mockData = {
      scout: `**MARKET SIZE**\nTAM for this category: ~$4.2B globally. SAM within target geography: ~$800M. Realistic SOM Year 1: $2-5M — and that assumes strong execution.\n\n**COMPETITOR LANDSCAPE**\n12-18 established players identified. Top 3 average 4.3/5 stars with 500+ reviews. Market saturation: MEDIUM-HIGH in the premium tier. A gap exists in the $15-25 range where no one dominates.\n\n**TREND SIGNALS**\nCategory growing at ~14% CAGR. VC investment hit $2.1B in 2025, but growth is decelerating. The easy-money phase is over.\n\n**COUNTER-SIGNAL**\nThree well-funded competitors launched in the last 18 months. You could be entering just as the window closes.\n\n**SCOUT VERDICT**: Market is real but competitive. Differentiation or niche play required.`,

      skeptic: `**VITAMIN vs ASPIRIN VERDICT**: VITAMIN\nThis solves a mild inconvenience, not acute pain. Customers have 3-4 adequate alternatives and none are losing sleep.\n\n**FAILURE MODE #1: No Switching Trigger**\nCurrent solutions aren't great but are good enough. Switching cost (learning, migration, habits) exceeds your marginal improvement. You're 10% better, not 10x better.\n\n**FAILURE MODE #2: CAC Death Spiral**\nCAC in this category: $60-120. At your price point, you need 8+ months retention to break even. Category churn averages 5-7% monthly. The math doesn't work.\n\n**FAILURE MODE #3: Feature, Not Product**\nWhat you're building is a checkbox feature inside any established player's product. It doesn't justify a standalone subscription.\n\n**FAILURE MODE #4: "AI" is Not a Moat**\nEvery competitor will add AI within 6 months. If "we use AI" is your differentiation, you have no differentiation.\n\n**THE HARDEST QUESTION**\nIf your target customer gets a push notification from your product and one from Netflix at the same time, which do they open? If it's Netflix, the problem isn't painful enough.\n\n**SURVIVABILITY RATING**: 4/10`,

      rival: `**THE THREAT: Market Leader ($25M funded, 400K users)**\n\nSpeaking as the competitor CEO:\n\n"We noticed your Product Hunt launch. Here's what happens:\n\nMonth 1-2: My product team has your core feature on the roadmap already. It's a 2-sprint build. We ship it as a free add-on in our $29/mo plan.\n\nMonth 3-4: I run retargeting ads on your brand keywords. My CAC: $12 (brand trust). Your CAC: $80+ (nobody knows you).\n\nMonth 5-6: I offer your first 200 customers a free 6-month migration. My 200 engineers vs your 2. This isn't a fair fight."\n\n**THE SNEAKY THREAT**: Google could add this as a free Workspace feature. They've killed 6 tools in this category before.\n\n**YOUR ONLY SURVIVAL PATH**\nThe after-hours / underserved segment. We don't serve it — too small for our business model. Own that niche before we notice.`,

      voice_of_customer: `**TOP 5 REAL PAINS** (ranked by severity):\n\n1. **TIER 1 — Payment Collection / Late Payments**: Customers actively lose money. "I'm owed $4,200 and the client is ghosting me." Hair-on-fire pain.\n\n2. **TIER 1 — Awkward Follow-Up Problem**: "I feel like a debt collector instead of a professional." Emotional labor customers hate.\n\n3. **TIER 2 — Pricing Confusion**: "What should I charge?" Persistent ache, not acute.\n\n4. **TIER 3 — Slow Interface / Bad UX**: Mild annoyance. Won't switch products for this.\n\n5. **TIER 3 — Limited Integrations**: Noticed occasionally. Not worth paying to solve.\n\n**FOUNDER ALIGNMENT**: MISALIGNED\nThe founder is building for Pains 4-5 (UX/integrations). The real money is in Pains 1-2 (payment collection). Completely different product.\n\n**HIDDEN OPPORTUNITY**\nAI payment collection assistant: escalating polite reminders, late-payment prediction, optional same-day factoring. Nobody serves this well.\n\n**WILLINGNESS TO PAY**: HIGH for Pains 1-2 (losing real money). LOW for Pains 4-5.`,

      strategist: `Pivot. The market pain is real, but the founder is targeting symptoms (bad UX) instead of the root cause (losing money to late payments). Voice of Customer found 2 Tier-1 pains completely underserved while the founder builds for Tier-3 annoyances. Redirect to payment collection — that's where wallets open without hesitation.`,
    }

    const delays = { scout: 1500, skeptic: 1200, rival: 1100, voice_of_customer: 1300, strategist: 1000 }

    for (const agent of AGENT_ORDER) {
      setState(prev => ({ ...prev, activeAgent: agent, statusMessage: `${agent.replace(/_/g, ' ')} is analyzing...` }))
      await new Promise(r => setTimeout(r, delays[agent]))
      setState(prev => ({
        ...prev,
        agents: { ...prev.agents, [agent]: mockData[agent] },
      }))
    }

    setState(prev => ({
      ...prev,
      status: 'complete',
      activeAgent: null,
      statusMessage: 'Debate complete.',
      verdict: {
        verdict: 'PIVOT',
        confidence: 74,
        summary: 'The core pain is real, but the proposed solution targets symptoms rather than root causes. Competitors already cover this space. The real opportunity — payment collection and late-payment automation — is one layer deeper and has strong willingness to pay.',
        kill_criteria: [
          { condition: 'Customer acquisition cost unsustainable', metric: 'CAC after $500 ad spend', threshold: '> $75 per signup' },
          { condition: 'Landing page conversion too low', metric: 'email waitlist signup rate', threshold: '< 5% of 200+ visitors' },
          { condition: 'Users prefer existing solutions', metric: 'customer interview responses', threshold: '> 60% say current tool is good enough' },
          { condition: 'Competitor neutralizes differentiation', metric: 'top competitor product updates', threshold: 'Ships equivalent feature for free within 6 months' },
          { condition: 'No willingness to pay', metric: 'pricing page click-through', threshold: '< 2% click Buy after seeing price' },
        ],
        opportunity_gaps: [
          'Payment collection / late-payment problem is Tier 1 pain with no strong solution',
          'After-hours / late-night segment completely underserved by incumbents',
          'Mobile-first experience is weak across all competitors',
        ],
        pivot_suggestions: [
          'AI payment collection assistant with escalating polite reminders',
          'Niche play: own the underserved segment incumbents ignore',
          'Go mobile-first where every competitor is weakest',
        ],
        pivot_to: 'Build an AI payment collection assistant: auto-sends escalating polite reminders, predicts late invoices, offers optional same-day factoring.',
        data_sources: {
          competitors_source: 'mock',
          competitor_count: 14,
          complaints_count: 10,
          trend_direction: 'GROWING',
        },
      },
    }))
  }

  const reset = () => setState(INITIAL_STATE)

  const isRunning = state.status === 'running'
  const isComplete = state.status === 'complete'

  return (
    <main className="min-h-screen p-6 md:p-10">
      <div className="max-w-3xl mx-auto">
        {/* Input view */}
        {state.status === 'idle' && (
          <div className="flex items-center justify-center min-h-[80vh]">
            <IdeaInput onSubmit={runAnalysis} isLoading={false} />
          </div>
        )}

        {/* Running / Complete view */}
        {(isRunning || isComplete) && (
          <div className="space-y-4">
            {/* Header bar */}
            <div className="flex items-center justify-between mb-6">
              <div>
                <h2 className="text-sm font-semibold text-gray-200">Debate Room</h2>
                {state.statusMessage && (
                  <p className="text-xs text-gray-500 mt-0.5">{state.statusMessage}</p>
                )}
              </div>
              {isComplete && (
                <button
                  onClick={reset}
                  className="flex items-center gap-1.5 text-xs text-gray-500 hover:text-gray-300 transition-colors"
                >
                  <RotateCcw className="w-3.5 h-3.5" />
                  New idea
                </button>
              )}
            </div>

            {/* Agent cards */}
            {AGENT_ORDER.map(agent => (
              <AgentCard
                key={agent}
                agent={agent}
                content={state.agents[agent] || null}
                isActive={state.activeAgent === agent}
                isComplete={!!state.agents[agent]}
              />
            ))}

            {/* Verdict + Kill Criteria + Data Sources */}
            {isComplete && state.verdict && (
              <div className="space-y-4 pt-2">
                <FinalVerdict
                  verdict={state.verdict.verdict as any}
                  confidence={state.verdict.confidence}
                  summary={state.verdict.summary}
                  opportunityGaps={state.verdict.opportunity_gaps}
                  pivotSuggestions={state.verdict.pivot_suggestions}
                  pivotTo={state.verdict.pivot_to}
                  testExperiment={state.verdict.test_experiment}
                />
                <KillCriteria criteria={state.verdict.kill_criteria} />
                {state.verdict.data_sources && (
                  <DataSources sources={state.verdict.data_sources} />
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </main>
  )
}
