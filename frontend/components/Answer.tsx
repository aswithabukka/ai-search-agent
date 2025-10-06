'use client'

import ReactMarkdown from 'react-markdown'
import { CheckCircle, Database } from 'lucide-react'

interface AnswerProps {
  answer: string
  confidenceScore: number
  cached?: boolean
}

export default function Answer({ answer, confidenceScore, cached }: AnswerProps) {
  const getConfidenceColor = (score: number) => {
    if (score >= 0.8) return 'text-green-400'
    if (score >= 0.6) return 'text-yellow-400'
    return 'text-red-400'
  }

  const getConfidenceLabel = (score: number) => {
    if (score >= 0.8) return 'High Confidence'
    if (score >= 0.6) return 'Medium Confidence'
    return 'Low Confidence'
  }

  return (
    <div className="bg-gray-800/50 backdrop-blur-sm rounded-xl p-6 border border-gray-700">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-2">
          <CheckCircle className="w-5 h-5 text-primary-500" />
          <h2 className="text-lg font-semibold text-white">Answer</h2>
        </div>
        <div className="flex items-center space-x-4">
          {cached && (
            <div className="flex items-center space-x-1 text-xs text-gray-400">
              <Database className="w-4 h-4" />
              <span>Cached</span>
            </div>
          )}
          <div className={`text-sm font-medium ${getConfidenceColor(confidenceScore)}`}>
            {getConfidenceLabel(confidenceScore)} ({Math.round(confidenceScore * 100)}%)
          </div>
        </div>
      </div>
      
      <div className="markdown-content prose prose-invert max-w-none">
        <ReactMarkdown>{answer}</ReactMarkdown>
      </div>
    </div>
  )
}
