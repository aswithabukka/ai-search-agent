'use client'

import { useState } from 'react'
import { Search, Settings } from 'lucide-react'

interface SearchBarProps {
  onSearch: (question: string, useReflection: boolean, useVoting: boolean) => void
  isLoading: boolean
}

export default function SearchBar({ onSearch, isLoading }: SearchBarProps) {
  const [question, setQuestion] = useState('')
  const [showSettings, setShowSettings] = useState(false)
  const [useReflection, setUseReflection] = useState(true)
  const [useVoting, setUseVoting] = useState(false)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (question.trim() && !isLoading) {
      onSearch(question, useReflection, useVoting)
    }
  }

  return (
    <div className="w-full">
      <form onSubmit={handleSubmit} className="relative">
        <div className="relative">
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask me anything..."
            disabled={isLoading}
            className="w-full bg-gray-800/50 backdrop-blur-sm border border-gray-700 focus:border-primary-500 focus:ring-2 focus:ring-primary-500/20 rounded-xl px-6 py-4 pr-24 text-white placeholder-gray-400 transition-all duration-200 disabled:opacity-50"
          />
          <div className="absolute right-2 top-1/2 -translate-y-1/2 flex items-center space-x-2">
            <button
              type="button"
              onClick={() => setShowSettings(!showSettings)}
              className="p-2 text-gray-400 hover:text-white transition-colors rounded-lg hover:bg-gray-700"
              title="Settings"
            >
              <Settings className="w-5 h-5" />
            </button>
            <button
              type="submit"
              disabled={isLoading || !question.trim()}
              className="bg-primary-600 hover:bg-primary-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white p-2 rounded-lg transition-colors"
            >
              <Search className="w-5 h-5" />
            </button>
          </div>
        </div>
      </form>

      {/* Settings Panel */}
      {showSettings && (
        <div className="mt-3 bg-gray-800/50 backdrop-blur-sm border border-gray-700 rounded-lg p-4 animate-fadeIn">
          <h3 className="text-sm font-semibold text-white mb-3">Search Options</h3>
          <div className="space-y-3">
            <label className="flex items-center space-x-3 cursor-pointer">
              <input
                type="checkbox"
                checked={useReflection}
                onChange={(e) => setUseReflection(e.target.checked)}
                className="w-4 h-4 text-primary-600 bg-gray-700 border-gray-600 rounded focus:ring-primary-500"
              />
              <div>
                <span className="text-sm text-white">Use Reflection</span>
                <p className="text-xs text-gray-400">Self-critique to improve answer quality</p>
              </div>
            </label>
            <label className="flex items-center space-x-3 cursor-pointer">
              <input
                type="checkbox"
                checked={useVoting}
                onChange={(e) => setUseVoting(e.target.checked)}
                className="w-4 h-4 text-primary-600 bg-gray-700 border-gray-600 rounded focus:ring-primary-500"
              />
              <div>
                <span className="text-sm text-white">Use Voting</span>
                <p className="text-xs text-gray-400">Generate multiple answers and select the best (slower)</p>
              </div>
            </label>
          </div>
        </div>
      )}
    </div>
  )
}
