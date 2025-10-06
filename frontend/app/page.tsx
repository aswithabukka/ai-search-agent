'use client'

import { useState } from 'react'
import SearchBar from '@/components/SearchBar'
import Answer from '@/components/Answer'
import ReasoningSteps from '@/components/ReasoningSteps'
import Sources from '@/components/Sources'
import Header from '@/components/Header'
import { QueryResult } from '@/types'

export default function Home() {
  const [result, setResult] = useState<QueryResult | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSearch = async (
    question: string,
    useReflection: boolean,
    useVoting: boolean
  ) => {
    setIsLoading(true)
    setError(null)
    setResult(null)

    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${apiUrl}/query`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question,
          use_reflection: useReflection,
          use_voting: useVoting,
          max_iterations: 3,
        }),
      })

      if (!response.ok) {
        throw new Error(`Error: ${response.statusText}`)
      }

      const data = await response.json()
      setResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900">
      <Header />
      
      <main className="container mx-auto px-4 py-8 max-w-5xl">
        {/* Hero Section */}
        {!result && !isLoading && (
          <div className="text-center mb-12 mt-20">
            <h1 className="text-5xl font-bold text-white mb-4">
              Ask Anything
            </h1>
            <p className="text-xl text-gray-400 mb-8">
              Powered by advanced AI agents with web search capabilities
            </p>
          </div>
        )}

        {/* Search Bar */}
        <div className={`${result || isLoading ? 'mb-8' : 'mb-12'}`}>
          <SearchBar onSearch={handleSearch} isLoading={isLoading} />
        </div>

        {/* Error Display */}
        {error && (
          <div className="bg-red-900/20 border border-red-500 text-red-200 px-6 py-4 rounded-lg mb-6">
            <p className="font-semibold">Error</p>
            <p>{error}</p>
          </div>
        )}

        {/* Loading State */}
        {isLoading && (
          <div className="space-y-6">
            <div className="bg-gray-800/50 backdrop-blur-sm rounded-xl p-8 border border-gray-700">
              <div className="flex items-center space-x-3 mb-4">
                <div className="w-2 h-2 bg-primary-500 rounded-full animate-pulse"></div>
                <div className="w-2 h-2 bg-primary-500 rounded-full animate-pulse delay-75"></div>
                <div className="w-2 h-2 bg-primary-500 rounded-full animate-pulse delay-150"></div>
                <span className="text-gray-400 ml-2">Searching and analyzing...</span>
              </div>
              <div className="space-y-3">
                <div className="h-4 bg-gray-700 rounded animate-pulse w-3/4"></div>
                <div className="h-4 bg-gray-700 rounded animate-pulse w-full"></div>
                <div className="h-4 bg-gray-700 rounded animate-pulse w-5/6"></div>
              </div>
            </div>
          </div>
        )}

        {/* Results */}
        {result && !isLoading && (
          <div className="space-y-6 animate-fadeIn">
            {/* Answer */}
            <Answer 
              answer={result.answer} 
              confidenceScore={result.confidence_score}
              cached={result.cached}
            />

            {/* Sources */}
            {result.sources && result.sources.length > 0 && (
              <Sources sources={result.sources} />
            )}

            {/* Reasoning Steps */}
            {result.reasoning_steps && result.reasoning_steps.length > 0 && (
              <ReasoningSteps steps={result.reasoning_steps} />
            )}
          </div>
        )}

        {/* Example Questions */}
        {!result && !isLoading && (
          <div className="mt-16">
            <h2 className="text-2xl font-semibold text-white mb-6 text-center">
              Try asking about...
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {[
                'What are the latest developments in AI?',
                'Explain quantum computing in simple terms',
                'What is the current state of climate change?',
                'How does blockchain technology work?',
              ].map((question, idx) => (
                <button
                  key={idx}
                  onClick={() => handleSearch(question, true, false)}
                  className="bg-gray-800/50 hover:bg-gray-800 border border-gray-700 hover:border-primary-500 text-gray-300 hover:text-white px-6 py-4 rounded-lg transition-all duration-200 text-left"
                >
                  {question}
                </button>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  )
}
