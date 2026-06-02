'use client'

import { useState } from 'react'
import { AlertTriangle, Bell, BellOff, CheckCircle2 } from 'lucide-react'

interface KillCriterion {
  condition: string
  metric: string
  threshold: string
  monitoring_active?: boolean
}

interface KillCriteriaProps {
  criteria: KillCriterion[]
}

export default function KillCriteria({ criteria }: KillCriteriaProps) {
  const [monitored, setMonitored] = useState<Set<number>>(new Set())

  const toggleMonitor = (i: number) => {
    setMonitored(prev => {
      const next = new Set(prev)
      if (next.has(i)) next.delete(i)
      else next.add(i)
      return next
    })
  }

  if (!criteria || criteria.length === 0) return null

  return (
    <div className="rounded-xl border border-red-900/40 bg-red-950/10 p-5">
      <div className="flex items-center gap-2 mb-4">
        <AlertTriangle className="w-4 h-4 text-red-500" />
        <h3 className="text-sm font-semibold text-red-400 uppercase tracking-wider">Kill Criteria</h3>
        <span className="ml-auto text-xs text-gray-600">Toggle to monitor</span>
      </div>

      <p className="text-xs text-gray-500 mb-4">
        These are falsifiable conditions. If any trigger, your thesis is broken.
        A score of "7.8/10" means nothing. These conditions mean everything.
      </p>

      <div className="space-y-3">
        {criteria.map((c, i) => (
          <div key={i} className="flex items-start gap-3 rounded-lg border border-red-900/20 bg-[#12121e] p-3">
            <span className="text-xs font-mono text-red-600 mt-0.5 shrink-0">#{i + 1}</span>
            <div className="flex-1 min-w-0">
              <p className="text-sm text-gray-200">{c.condition}</p>
              <div className="mt-1.5 flex flex-wrap gap-2">
                <span className="text-xs rounded bg-gray-800 px-2 py-0.5 text-gray-400">
                  Metric: {c.metric}
                </span>
                <span className="text-xs rounded bg-red-900/30 px-2 py-0.5 text-red-400">
                  Kill if: {c.threshold}
                </span>
              </div>
            </div>
            <button
              onClick={() => toggleMonitor(i)}
              className={`shrink-0 p-1.5 rounded-lg transition-colors ${
                monitored.has(i)
                  ? 'bg-red-500/20 text-red-400'
                  : 'bg-gray-800 text-gray-600 hover:text-gray-400'
              }`}
              title={monitored.has(i) ? 'Stop monitoring' : 'Monitor this criterion'}
            >
              {monitored.has(i) ? <Bell className="w-3.5 h-3.5" /> : <BellOff className="w-3.5 h-3.5" />}
            </button>
          </div>
        ))}
      </div>

      {monitored.size > 0 && (
        <div className="mt-4 flex items-center gap-2 rounded-lg border border-green-900/30 bg-green-950/20 px-3 py-2.5">
          <CheckCircle2 className="w-3.5 h-3.5 text-green-500 shrink-0" />
          <p className="text-xs text-green-400">
            Sentinel is watching {monitored.size} criterion{monitored.size > 1 ? 'a' : ''}. You'll be alerted when the thesis breaks.
          </p>
        </div>
      )}
    </div>
  )
}
