'use client'

import { useState } from 'react'
import { ChevronDown, ChevronUp, Loader2 } from 'lucide-react'
import clsx from 'clsx'

const AGENT_CONFIG = {
  scout: {
    name: 'Scout',
    subtitle: 'Market Intelligence',
    color: 'blue',
    borderColor: 'border-blue-500/30',
    bgColor: 'bg-blue-950/10',
    badgeColor: 'bg-blue-500/10 text-blue-400 border-blue-500/20',
    dotColor: 'bg-blue-500',
    icon: '🔭',
  },
  skeptic: {
    name: 'Skeptic',
    subtitle: 'Idea Assassin',
    color: 'red',
    borderColor: 'border-red-500/30',
    bgColor: 'bg-red-950/10',
    badgeColor: 'bg-red-500/10 text-red-400 border-red-500/20',
    dotColor: 'bg-red-500',
    icon: '🗡️',
  },
  rival: {
    name: 'Rival',
    subtitle: 'Competitor Simulation',
    color: 'amber',
    borderColor: 'border-amber-500/30',
    bgColor: 'bg-amber-950/10',
    badgeColor: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
    dotColor: 'bg-amber-500',
    icon: '⚔️',
  },
  voice_of_customer: {
    name: 'Voice of Customer',
    subtitle: 'Pain Mining',
    color: 'purple',
    borderColor: 'border-purple-500/30',
    bgColor: 'bg-purple-950/10',
    badgeColor: 'bg-purple-500/10 text-purple-400 border-purple-500/20',
    dotColor: 'bg-purple-500',
    icon: '🎙️',
  },
  strategist: {
    name: 'Strategist',
    subtitle: 'Final Verdict',
    color: 'emerald',
    borderColor: 'border-emerald-500/30',
    bgColor: 'bg-emerald-950/10',
    badgeColor: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
    dotColor: 'bg-emerald-500',
    icon: '⚖️',
  },
}

interface AgentCardProps {
  agent: keyof typeof AGENT_CONFIG
  content: string | null
  isActive: boolean
  isComplete: boolean
}

export default function AgentCard({ agent, content, isActive, isComplete }: AgentCardProps) {
  const [expanded, setExpanded] = useState(true)
  const config = AGENT_CONFIG[agent]

  return (
    <div
      className={clsx(
        'agent-card border transition-all duration-500',
        config.borderColor,
        config.bgColor,
        isActive && 'ring-1 ring-offset-1 ring-offset-[#0a0a0f]',
        isActive && `ring-${config.color}-500/50`,
        isComplete && 'slide-in',
      )}
    >
      <div
        className="flex items-center justify-between cursor-pointer"
        onClick={() => content && setExpanded(!expanded)}
      >
        <div className="flex items-center gap-3">
          <span className="text-xl">{config.icon}</span>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-sm font-semibold text-gray-100">{config.name}</span>
              <span className={clsx('text-xs rounded-full border px-2 py-0.5', config.badgeColor)}>
                {config.subtitle}
              </span>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {isActive && !isComplete && (
            <Loader2 className="w-4 h-4 text-gray-400 animate-spin" />
          )}
          {isComplete && (
            <span className={clsx('w-2 h-2 rounded-full', config.dotColor)} />
          )}
          {content && (expanded ? <ChevronUp className="w-3.5 h-3.5 text-gray-600" /> : <ChevronDown className="w-3.5 h-3.5 text-gray-600" />)}
        </div>
      </div>

      {isActive && !content && (
        <div className="mt-3 flex items-center gap-1.5 text-xs text-gray-500">
          <span className="w-1 h-3 bg-gray-600 rounded cursor-blink" />
          Analyzing...
        </div>
      )}

      {content && expanded && (
        <div className="mt-4 text-sm text-gray-300 leading-relaxed whitespace-pre-wrap border-t border-gray-800 pt-4">
          {content}
        </div>
      )}
    </div>
  )
}
