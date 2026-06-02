'use client'

import { TrendingUp, RotateCcw, XCircle, FlaskConical, Lightbulb } from 'lucide-react'
import clsx from 'clsx'

const VERDICT_CONFIG = {
  GO: {
    label: 'GO',
    icon: TrendingUp,
    color: 'text-emerald-400',
    bg: 'bg-emerald-950/30',
    border: 'border-emerald-500/40',
    description: 'The agents see a real opportunity. Move fast — but watch your kill criteria.',
  },
  PIVOT: {
    label: 'PIVOT',
    icon: RotateCcw,
    color: 'text-amber-400',
    bg: 'bg-amber-950/30',
    border: 'border-amber-500/40',
    description: 'The core pain is real, but this exact solution is wrong. There is a better angle.',
  },
  KILL: {
    label: 'KILL',
    icon: XCircle,
    color: 'text-red-400',
    bg: 'bg-red-950/30',
    border: 'border-red-500/40',
    description: 'Cut losses. The market, competitors, or economics don\'t support this idea.',
  },
  TEST_FIRST: {
    label: 'TEST FIRST',
    icon: FlaskConical,
    color: 'text-blue-400',
    bg: 'bg-blue-950/30',
    border: 'border-blue-500/40',
    description: 'Too early to know. Run a cheap experiment before building anything.',
  },
}

interface FinalVerdictProps {
  verdict: keyof typeof VERDICT_CONFIG
  confidence: number
  summary: string
  opportunityGaps: string[]
  pivotSuggestions: string[]
  pivotTo?: string | null
  testExperiment?: string | null
}

export default function FinalVerdict({
  verdict,
  confidence,
  summary,
  opportunityGaps,
  pivotSuggestions,
  pivotTo,
  testExperiment,
}: FinalVerdictProps) {
  const config = VERDICT_CONFIG[verdict] || VERDICT_CONFIG.TEST_FIRST
  const Icon = config.icon

  return (
    <div className={clsx('rounded-xl border p-5', config.border, config.bg)}>
      {/* Verdict header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <Icon className={clsx('w-6 h-6', config.color)} />
          <div>
            <div className={clsx('text-2xl font-black tracking-widest', config.color)}>
              {config.label}
            </div>
            <div className="text-xs text-gray-500 mt-0.5">{config.description}</div>
          </div>
        </div>

        {/* Confidence meter */}
        <div className="text-right">
          <div className="text-2xl font-bold text-gray-200">{confidence}<span className="text-sm text-gray-500">%</span></div>
          <div className="text-xs text-gray-500">confidence</div>
          <div className="mt-1 w-16 h-1 bg-gray-800 rounded-full overflow-hidden">
            <div
              className={clsx('h-full rounded-full transition-all', config.color.replace('text-', 'bg-'))}
              style={{ width: `${confidence}%` }}
            />
          </div>
        </div>
      </div>

      {/* Summary */}
      <p className="text-sm text-gray-300 leading-relaxed border-t border-gray-800 pt-4 mb-4">
        {summary}
      </p>

      {/* Pivot recommendation */}
      {pivotTo && (
        <div className="rounded-lg border border-amber-900/30 bg-amber-950/20 p-3 mb-4">
          <p className="text-xs text-amber-400 font-semibold mb-1">Pivot Direction</p>
          <p className="text-sm text-gray-300">{pivotTo}</p>
        </div>
      )}

      {/* Test experiment */}
      {testExperiment && (
        <div className="rounded-lg border border-blue-900/30 bg-blue-950/20 p-3 mb-4">
          <p className="text-xs text-blue-400 font-semibold mb-1">Validation Experiment</p>
          <p className="text-sm text-gray-300">{testExperiment}</p>
        </div>
      )}

      {/* Opportunity gaps */}
      {opportunityGaps && opportunityGaps.length > 0 && (
        <div className="mb-4">
          <div className="flex items-center gap-2 mb-2">
            <Lightbulb className="w-3.5 h-3.5 text-yellow-500" />
            <span className="text-xs font-semibold text-yellow-500 uppercase tracking-wider">Opportunity Gaps</span>
          </div>
          <ul className="space-y-1.5">
            {opportunityGaps.map((gap, i) => (
              <li key={i} className="flex items-start gap-2 text-sm text-gray-300">
                <span className="text-yellow-600 mt-0.5 shrink-0">→</span>
                {gap}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Pivot suggestions */}
      {pivotSuggestions && pivotSuggestions.length > 0 && (
        <div>
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">Alternative Angles</p>
          <div className="flex flex-wrap gap-2">
            {pivotSuggestions.map((p, i) => (
              <span key={i} className="text-xs rounded-lg border border-gray-700 bg-gray-900 px-3 py-1.5 text-gray-400">
                {p}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
