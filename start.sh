#!/bin/bash

# Startup script for Perplexity AI Clone

echo "🚀 Starting Intelligent Agent System..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "📝 Please edit .env and add your API keys before continuing."
    exit 1
fi

# Check for required API keys
if ! grep -q "OPENAI_API_KEY=sk-" .env && ! grep -q "OPENAI_API_KEY=your_" .env; then
    echo "⚠️  OPENAI_API_KEY not set in .env"
fi

if ! grep -q "TAVILY_API_KEY=tvly-" .env && ! grep -q "TAVILY_API_KEY=your_" .env; then
    echo "⚠️  TAVILY_API_KEY not set in .env"
fi

# Check if Docker is available
if command -v docker-compose &> /dev/null; then
    echo "🐳 Starting with Docker Compose..."
    docker-compose up -d
    echo ""
    echo "✅ Services started!"
    echo "   Frontend: http://localhost:3000"
    echo "   Backend:  http://localhost:8000"
    echo "   API Docs: http://localhost:8000/docs"
    echo ""
    echo "📊 View logs: docker-compose logs -f"
    echo "🛑 Stop services: docker-compose down"
else
    echo "⚠️  Docker Compose not found. Please install Docker or run services manually."
    echo ""
    echo "Manual startup:"
    echo "  1. Backend:  cd backend && uvicorn main:app --reload"
    echo "  2. Frontend: cd frontend && npm run dev"
fi
