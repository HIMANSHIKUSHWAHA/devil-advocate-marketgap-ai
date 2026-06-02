'use client'

import { useState } from 'react'
import { Zap, MapPin, Tag, ChevronDown } from 'lucide-react'

const DEMO_IDEAS = [
  { idea: "I want to open a matcha dessert cafe in Bellevue, WA", location: "Bellevue, WA", category: "cafe_restaurant" },
  { idea: "Build an AI invoice tracker for freelancers", location: "", category: "saas_startup" },
  { idea: "Open a boutique fitness studio in Capitol Hill, Seattle", location: "Capitol Hill, Seattle", category: "fitness_wellness" },
]

const CATEGORIES = [
  { value: "cafe_restaurant", label: "Cafe / Restaurant" },
  { value: "fitness_wellness", label: "Fitness / Wellness" },
  { value: "saas_startup", label: "SaaS Startup" },
  { value: "retail", label: "Retail" },
  { value: "other", label: "Other" },
]

interface IdeaInputProps {
  onSubmit: (data: { idea: string; location: string; category: string }) => void
  isLoading: boolean
}

export default function IdeaInput({ onSubmit, isLoading }: IdeaInputProps) {
  const [idea, setIdea] = useState('')
  const [location, setLocation] = useState('')
  const [category, setCategory] = useState('other')

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!idea.trim() || isLoading) return
    onSubmit({ idea, location, category })
  }

  const loadDemo = (demo: typeof DEMO_IDEAS[0]) => {
    setIdea(demo.idea)
    setLocation(demo.location)
    setCategory(demo.category)
  }

  return (
    <div className="w-full max-w-2xl mx-auto">
      {/* Header */}
      <div className="text-center mb-8">
        <div className="inline-flex items-center gap-2 rounded-full border border-red-500/30 bg-red-950/20 px-4 py-1.5 text-xs text-red-400 mb-4 tracking-widest uppercase">
          <span className="w-1.5 h-1.5 rounded-full bg-red-500 animate-pulse" />
          Adversarial Market Intelligence
        </div>
        <h1 className="text-3xl font-bold text-white mb-2">
          Devil's Advocate AI
        </h1>
        <p className="text-gray-400 text-sm leading-relaxed">
          Every other tool tells you why your idea will work.<br />
          <span className="text-red-400">We tell you why it won't</span> — before the market does.
        </p>
      </div>

      {/* Demo presets */}
      <div className="flex flex-wrap gap-2 justify-center mb-6">
        {DEMO_IDEAS.map((demo, i) => (
          <button
            key={i}
            onClick={() => loadDemo(demo)}
            className="text-xs rounded-lg border border-gray-700 bg-gray-900 px-3 py-1.5 text-gray-400 hover:border-gray-500 hover:text-gray-200 transition-colors"
          >
            Demo {i + 1}
          </button>
        ))}
      </div>

      {/* Form */}
      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="relative">
          <textarea
            value={idea}
            onChange={e => setIdea(e.target.value)}
            placeholder="Describe your business idea... (e.g. 'I want to open a matcha cafe in Bellevue' or 'Build an AI tool for freelancers')"
            rows={3}
            className="w-full rounded-xl border border-gray-700 bg-[#12121e] px-4 py-3 text-sm text-gray-100 placeholder-gray-600 resize-none focus:border-gray-500 focus:outline-none transition-colors"
          />
          <div className="absolute bottom-3 right-3 text-xs text-gray-600">
            {idea.length}/500
          </div>
        </div>

        <div className="grid grid-cols-2 gap-3">
          <div className="relative">
            <MapPin className="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-gray-500" />
            <input
              type="text"
              value={location}
              onChange={e => setLocation(e.target.value)}
              placeholder="Location (optional)"
              className="w-full rounded-xl border border-gray-700 bg-[#12121e] pl-9 pr-4 py-2.5 text-sm text-gray-100 placeholder-gray-600 focus:border-gray-500 focus:outline-none transition-colors"
            />
          </div>

          <div className="relative">
            <Tag className="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-gray-500" />
            <select
              value={category}
              onChange={e => setCategory(e.target.value)}
              className="w-full appearance-none rounded-xl border border-gray-700 bg-[#12121e] pl-9 pr-8 py-2.5 text-sm text-gray-100 focus:border-gray-500 focus:outline-none transition-colors cursor-pointer"
            >
              {CATEGORIES.map(c => (
                <option key={c.value} value={c.value}>{c.label}</option>
              ))}
            </select>
            <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-gray-500 pointer-events-none" />
          </div>
        </div>

        <button
          type="submit"
          disabled={!idea.trim() || isLoading}
          className="w-full flex items-center justify-center gap-2 rounded-xl bg-red-600 hover:bg-red-500 disabled:bg-gray-800 disabled:text-gray-600 disabled:cursor-not-allowed px-6 py-3 text-sm font-semibold text-white transition-all"
        >
          <Zap className="w-4 h-4" />
          {isLoading ? 'Agents are deliberating...' : 'Run the Adversarial Analysis'}
        </button>
      </form>
    </div>
  )
}
