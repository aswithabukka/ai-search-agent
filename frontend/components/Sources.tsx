'use client'

import { ExternalLink, BookOpen } from 'lucide-react'
import { Source } from '@/types'

interface SourcesProps {
  sources: Source[]
}

export default function Sources({ sources }: SourcesProps) {
  return (
    <div className="bg-gray-800/50 backdrop-blur-sm rounded-xl p-6 border border-gray-700">
      <div className="flex items-center space-x-2 mb-4">
        <BookOpen className="w-5 h-5 text-primary-500" />
        <h2 className="text-lg font-semibold text-white">Sources</h2>
        <span className="text-sm text-gray-400">({sources.length})</span>
      </div>
      
      <div className="space-y-3">
        {sources.map((source, idx) => (
          <a
            key={idx}
            href={source.url}
            target="_blank"
            rel="noopener noreferrer"
            className="block bg-gray-900/50 hover:bg-gray-900 border border-gray-700 hover:border-primary-500 rounded-lg p-4 transition-all duration-200 group"
          >
            <div className="flex items-start justify-between">
              <div className="flex-1 min-w-0">
                <div className="flex items-center space-x-2 mb-1">
                  <h3 className="text-white font-medium group-hover:text-primary-400 transition-colors truncate">
                    {source.title}
                  </h3>
                  <ExternalLink className="w-4 h-4 text-gray-400 group-hover:text-primary-400 flex-shrink-0" />
                </div>
                <p className="text-sm text-gray-400 line-clamp-2 mb-2">
                  {source.snippet}
                </p>
                <p className="text-xs text-gray-500 truncate">
                  {source.url}
                </p>
              </div>
              {source.relevance_score !== undefined && (
                <div className="ml-4 flex-shrink-0">
                  <div className="text-xs text-gray-400">
                    {Math.round(source.relevance_score * 100)}% relevant
                  </div>
                </div>
              )}
            </div>
          </a>
        ))}
      </div>
    </div>
  )
}
