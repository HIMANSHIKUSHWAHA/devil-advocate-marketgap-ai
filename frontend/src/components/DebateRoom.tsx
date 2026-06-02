'use client'

import { Shield, Activity } from 'lucide-react'

interface DataSourcesProps {
  sources: {
    competitors_source: string
    competitor_count: number
    complaints_count: number
    trend_direction: string
  }
}

export default function DataSources({ sources }: DataSourcesProps) {
  if (!sources) return null

  const sourceLabels: Record<string, string> = {
    bizdata: 'BizData (live)',
    openstreetmap: 'OpenStreetMap (live)',
    yelp: 'Yelp (live)',
    mock: 'Sample data',
    demo: 'Demo mode',
  }

  const trendColors: Record<string, string> = {
    GROWING: 'text-emerald-400',
    STABLE: 'text-yellow-400',
    DECLINING: 'text-red-400',
  }

  return (
    <div className="rounded-xl border border-gray-800 bg-[#12121e] p-4">
      <div className="flex items-center gap-2 mb-3">
        <Activity className="w-3.5 h-3.5 text-gray-500" />
        <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Data Sources</span>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <div>
          <p className="text-xs text-gray-600">Competitors</p>
          <p className="text-sm text-gray-300 font-mono">{sources.competitor_count}</p>
          <p className="text-[10px] text-gray-600">{sourceLabels[sources.competitors_source] || sources.competitors_source}</p>
        </div>
        <div>
          <p className="text-xs text-gray-600">Complaints Mined</p>
          <p className="text-sm text-gray-300 font-mono">{sources.complaints_count}</p>
          <p className="text-[10px] text-gray-600">Reddit + Reviews</p>
        </div>
        <div>
          <p className="text-xs text-gray-600">Market Trend</p>
          <p className={`text-sm font-mono font-semibold ${trendColors[sources.trend_direction] || 'text-gray-400'}`}>
            {sources.trend_direction}
          </p>
          <p className="text-[10px] text-gray-600">Tavily Search</p>
        </div>
        <div>
          <p className="text-xs text-gray-600">LLM Engine</p>
          <p className="text-sm text-gray-300 font-mono">Groq</p>
          <p className="text-[10px] text-gray-600">Llama 3.3 70B</p>
        </div>
      </div>
    </div>
  )
}
