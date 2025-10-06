'use client'

import { useState } from 'react'
import { ChevronDown, ChevronUp, Brain } from 'lucide-react'

interface ReasoningStepsProps {
  steps: string[]
}

export default function ReasoningSteps({ steps }: ReasoningStepsProps) {
  const [isExpanded, setIsExpanded] = useState(false)

  return (
    <div className="bg-gray-800/50 backdrop-blur-sm rounded-xl border border-gray-700 overflow-hidden">
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-full flex items-center justify-between p-6 hover:bg-gray-800/30 transition-colors"
      >
        <div className="flex items-center space-x-2">
          <Brain className="w-5 h-5 text-primary-500" />
          <h2 className="text-lg font-semibold text-white">Reasoning Process</h2>
          <span className="text-sm text-gray-400">({steps.length} steps)</span>
        </div>
        {isExpanded ? (
          <ChevronUp className="w-5 h-5 text-gray-400" />
        ) : (
          <ChevronDown className="w-5 h-5 text-gray-400" />
        )}
      </button>
      
      {isExpanded && (
        <div className="px-6 pb-6 space-y-3 animate-fadeIn">
          {steps.map((step, idx) => (
            <div key={idx} className="flex items-start space-x-3">
              <div className="flex-shrink-0 w-6 h-6 bg-primary-600 rounded-full flex items-center justify-center text-xs text-white font-medium mt-0.5">
                {idx + 1}
              </div>
              <div className="flex-1 bg-gray-900/50 rounded-lg p-3">
                <p className="text-sm text-gray-300">{step}</p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
