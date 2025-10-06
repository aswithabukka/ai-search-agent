export interface Source {
  title: string
  url: string
  snippet: string
  relevance_score?: number
}

export interface QueryResult {
  answer: string
  sources: Source[]
  reasoning_steps: string[]
  confidence_score: number
  timestamp: string
  cached?: boolean
}
