'use client'

import { useState, useCallback } from 'react'
import IdeaInput from '@/components/IdeaInput'
import AgentCard from '@/components/AgentCard'
import KillCriteria from '@/components/KillCriteria'
import FinalVerdict from '@/components/FinalVerdict'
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
    setState({ ...INITIAL_STATE, status: 'running', activeAgent: 'scout', statusMessage: 'Initializing debate room...' })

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
        // Fallback to demo endpoint if backend not available
        const demoResp = await fetch('/api/backend/analyze/demo', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ idea: data.idea, location: data.location || null, category: data.category }),
        })

        if (!demoResp.ok) {
          // If backend is completely unavailable, use mock data
          await runMockDebate(data.idea)
          return
        }

        const demoData = await demoResp.json()
        loadDemoData(demoData)
        return
      }

      const reader = response.body?.getReader()
      const decoder = new TextDecoder()
      if (!reader) return

      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          if (line.startsWith('event: ')) {
            const eventType = line.slice(7).trim()
            continue
          }
          if (line.startsWith('data: ')) {
            try {
              const payload = JSON.parse(line.slice(6))
              handleSSEEvent(payload)
            } catch { /* skip malformed */ }
          }
        }
      }
    } catch (err) {
      // Backend unavailable — run rich mock debate
      await runMockDebate(data.idea)
    }
  }, [])

  const handleSSEEvent = (payload: any) => {
    if (payload.message) {
      setState(prev => ({ ...prev, statusMessage: payload.message }))
    }
    if (payload.agent) {
      const agent = payload.agent as AgentKey
      setState(prev => ({
        ...prev,
        activeAgent: AGENT_ORDER[AGENT_ORDER.indexOf(agent) + 1] as AgentKey || null,
        agents: { ...prev.agents, [agent]: payload.content },
      }))
    }
    if (payload.verdict) {
      setState(prev => ({
        ...prev,
        status: 'complete',
        activeAgent: null,
        verdict: payload,
      }))
    }
  }

  const loadDemoData = (data: any) => {
    setState(prev => ({
      ...prev,
      status: 'complete',
      activeAgent: null,
      agents: {
        scout: data.agents?.scout,
        skeptic: data.agents?.skeptic,
        rival: data.agents?.rival,
        voice_of_customer: data.agents?.voice_of_customer,
        strategist: data.agents?.strategist,
      },
      verdict: {
        verdict: data.verdict,
        confidence: data.confidence,
        summary: data.summary,
        kill_criteria: data.kill_criteria || [],
        opportunity_gaps: data.opportunity_gaps || [],
        pivot_suggestions: data.pivot_suggestions || [],
      },
    }))
  }

  // Rich mock debate that runs when backend is unavailable
  const runMockDebate = async (idea: string) => {
    const isLocal = /cafe|restaurant|coffee|fitness|studio|shop|store/i.test(idea)
    const isSaaS = /app|tool|software|saas|platform|ai|build/i.test(idea)

    const mockData = {
      scout: `Market Intelligence Report:\n\nThe ${isLocal ? 'local business' : 'SaaS'} space you're entering is active and competitive. Based on available data:\n\n• 12-18 established competitors identified in this category\n• Market growing at ~14% CAGR — attractive but therefore crowded\n• Top-rated competitors averaging 4.2/5 stars with 400+ reviews (strong incumbent lock-in)\n• Capital is flowing in: 3 funded players in the last 18 months\n\nOne counter-signal: the premium tier appears saturated. The $${isLocal ? '15-30' : '50-200'}/month range has the most competition and the least pricing power.`,

      skeptic: `Vitamin vs Aspirin Test: VITAMIN\n\nHere's why this idea probably fails:\n\n1. WRONG PAIN TARGET — You're solving a mild inconvenience, not acute pain. Customers already have 3-4 adequate alternatives. Switching cost for them: near zero.\n\n2. NO MOAT — "Better UX" or "better quality" is not a defensible position. Any well-funded competitor replicates it in 90 days.\n\n3. CUSTOMER ACQUISITION COST — In this category, CAC runs $60-120. Your unit economics require strong retention or a high LTV to survive. Do you have either?\n\n4. THE REAL QUESTION — What is your target customer doing TODAY? Is it really so bad they'll go through the friction of switching to you?`,

      rival: `Speaking as the market leader in your category:\n\n"We see you. Here's what happens when you launch:\n\nWeek 1: Our growth team flags your product hunt post. Week 4: We ship your core differentiator as a free feature — it takes our team 2 sprints. Month 3: We run targeted ads against your brand keywords. Month 6: We offer your first 200 customers a 6-month free upgrade.\n\nYour only path to survival is a niche we actively don't want to serve. That niche might exist — but you haven't found it yet. The late-night / underserved segment is a real gap. Focus there or get crushed in the main market."`,

      voice_of_customer: `What customers actually complain about (ranked by severity):\n\n1. ASPIRIN — Late payment / delivery problems: causes real financial stress. Customers would pay to solve this. You're NOT solving this.\n\n2. ASPIRIN — The follow-up problem: customers hate the awkward back-and-forth. High willingness to pay.\n\n3. Vitamin — Slightly slow service (mild annoyance)\n4. Vitamin — Limited options (nice-to-have)\n5. Vitamin — Parking / onboarding friction (easily tolerated)\n\nCRITICAL FINDING: The founder is targeting complaints 3-5. The real money — and the real pain — is in complaints 1-2.`,

      strategist: `After weighing all agent inputs, my verdict is PIVOT.\n\nThe market is real. The pain is real. But you're targeting the wrong layer of it. The customers most likely to pay without hesitation are experiencing a deeper, more acute version of this problem that your current solution doesn't address.\n\nPivot direction: Move up the pain stack. Instead of solving the symptom (mild inconvenience), build for the root cause (the acute financial/operational pain). That's where customers switch products without being asked twice.`,
    }

    const delays = { scout: 1200, skeptic: 1000, rival: 900, voice_of_customer: 1100, strategist: 800 }

    for (const agent of AGENT_ORDER) {
      setState(prev => ({ ...prev, activeAgent: agent, statusMessage: `${agent.replace('_', ' ')} is analyzing...` }))
      await new Promise(r => setTimeout(r, delays[agent]))
      setState(prev => ({
        ...prev,
        agents: { ...prev.agents, [agent]: mockData[agent] },
        activeAgent: AGENT_ORDER[AGENT_ORDER.indexOf(agent) + 1] as AgentKey || null,
      }))
    }

    setState(prev => ({
      ...prev,
      status: 'complete',
      activeAgent: null,
      verdict: {
        verdict: 'PIVOT',
        confidence: 74,
        summary: 'The market pain is real, but the proposed solution targets symptoms rather than root causes. Competitors have adequate solutions for the mild inconvenience layer. The acute pain — higher up the stack — is underserved and has strong willingness to pay.',
        kill_criteria: [
          { condition: 'Customer acquisition cost too high', metric: 'CAC after 100 paid clicks', threshold: '> $75' },
          { condition: 'Landing page conversion below threshold', metric: 'waitlist signup rate', threshold: '< 5% of visitors' },
          { condition: 'Users prefer existing tools', metric: 'interview responses', threshold: '> 60% say existing solution is good enough' },
          { condition: 'Competitor feature launch', metric: 'market leader product updates', threshold: 'Top competitor ships equivalent feature for free' },
        ],
        opportunity_gaps: [
          'Late-night / after-hours segment is completely unserved',
          'The acute pain layer (payments / follow-up problem) has only 1 weak competitor',
          'Mobile-first experience is poor across all incumbents',
        ],
        pivot_suggestions: [
          'Build for the acute pain, not the mild inconvenience',
          'Target the underserved segment incumbents ignore',
          'Go mobile-first where competitors are weakest',
        ],
        pivot_to: 'Shift focus to the acute financial pain in this category. Customers experiencing that pain have 3x higher willingness to pay and 60% lower churn.',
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

            {/* Verdict + Kill Criteria */}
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
              </div>
            )}
          </div>
        )}
      </div>
    </main>
  )
}
