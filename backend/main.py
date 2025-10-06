import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn
from datetime import datetime

from agent_system import IntelligentAgent
from cache_manager import CacheManager

app = FastAPI(title="Intelligent Agent API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
cache_manager = CacheManager()
agent = IntelligentAgent(cache_manager=cache_manager)


class QueryRequest(BaseModel):
    question: str
    use_reflection: bool = True
    use_voting: bool = False
    max_iterations: int = 3


class Source(BaseModel):
    title: str
    url: str
    snippet: str
    relevance_score: Optional[float] = None


class QueryResponse(BaseModel):
    answer: str
    sources: List[Source]
    reasoning_steps: List[str]
    confidence_score: float
    timestamp: str
    cached: bool = False


@app.get("/")
async def root():
    return {
        "message": "Intelligent Agent API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Process a user query using the intelligent agent system.
    """
    try:
        # Check cache first
        cached_result = cache_manager.get(request.question)
        if cached_result:
            cached_result["cached"] = True
            return QueryResponse(**cached_result)
        
        # Process query with agent
        result = await agent.process_query(
            question=request.question,
            use_reflection=request.use_reflection,
            use_voting=request.use_voting,
            max_iterations=request.max_iterations
        )
        
        # Cache the result
        cache_manager.set(request.question, result)
        
        return QueryResponse(**result)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/clear-cache")
async def clear_cache():
    """Clear the cache."""
    try:
        cache_manager.clear()
        return {"message": "Cache cleared successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
