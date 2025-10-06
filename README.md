# 🤖 Intelligent Agent System - Perplexity AI Clone

An advanced AI research assistant that answers questions by dynamically searching the web, retrieving relevant information, and generating accurate, well-cited answers. Built with multi-step workflows including prompt chaining, routing, reflection, and voting to improve reliability and reduce hallucinations.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11-blue.svg)
![Node](https://img.shields.io/badge/node-18+-green.svg)

## ✨ Features

- **🔍 Intelligent Web Search**: Leverages Tavily API for real-time web search and information retrieval
- **🧠 Multi-Step Reasoning**: Implements advanced workflows:
  - **Query Routing**: Classifies questions to optimize processing
  - **Reflection**: Self-critique mechanism to improve answer quality
  - **Voting**: Generates multiple candidate answers and selects the best one
- **📚 Source Citations**: All answers include well-cited sources with URLs
- **⚡ Redis Caching**: Fast response times with intelligent caching layer
- **🎨 Modern UI**: Beautiful, responsive interface built with Next.js and Tailwind CSS
- **🐳 Docker Support**: Easy deployment with Docker Compose

## 🏗️ Architecture

```
┌─────────────────┐
│   Frontend      │
│   (Next.js)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐      ┌──────────────┐
│   FastAPI       │◄────►│    Redis     │
│   Backend       │      │    Cache     │
└────────┬────────┘      └──────────────┘
         │
         ▼
┌─────────────────┐
│   LangChain     │
│   Agent System  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐      ┌──────────────┐
│   OpenAI GPT-4  │      │  Tavily API  │
│                 │      │ (Web Search) │
└─────────────────┘      └──────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (optional)
- OpenAI API Key
- Tavily API Key

### Option 1: Docker (Recommended)

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd perplexity-ai-clone
```

2. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env and add your API keys
```

3. **Start the services**
```bash
docker-compose up -d
```

4. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Option 2: Local Development

#### Backend Setup

1. **Navigate to backend directory**
```bash
cd backend
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env and add your API keys
```

5. **Start Redis (optional)**
```bash
# Using Docker
docker run -d -p 6379:6379 redis:7-alpine

# Or install Redis locally
# macOS: brew install redis && redis-server
# Ubuntu: sudo apt install redis-server && redis-server
```

6. **Run the backend**
```bash
uvicorn main:app --reload
```

#### Frontend Setup

1. **Navigate to frontend directory**
```bash
cd frontend
```

2. **Install dependencies**
```bash
npm install
```

3. **Set up environment variables**
```bash
# Create .env.local
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
```

4. **Run the frontend**
```bash
npm run dev
```

## 🔑 API Keys Setup

### OpenAI API Key
1. Visit https://platform.openai.com/api-keys
2. Create a new API key
3. Add to `.env`: `OPENAI_API_KEY=sk-...`

### Tavily API Key
1. Visit https://tavily.com
2. Sign up and get your API key
3. Add to `.env`: `TAVILY_API_KEY=tvly-...`

## 📖 Usage

### Basic Query
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are the latest developments in AI?",
    "use_reflection": true,
    "use_voting": false,
    "max_iterations": 3
  }'
```

### With Reflection (Recommended)
Enables self-critique to improve answer quality:
```json
{
  "question": "Explain quantum computing",
  "use_reflection": true,
  "use_voting": false
}
```

### With Voting (Slower, Higher Quality)
Generates multiple answers and selects the best:
```json
{
  "question": "Compare Python and JavaScript",
  "use_reflection": true,
  "use_voting": true
}
```

## 🛠️ Tech Stack

### Backend
- **Python 3.11**: Core language
- **FastAPI**: High-performance web framework
- **LangChain**: Agent orchestration framework
- **OpenAI GPT-4**: Large language model
- **Tavily API**: Web search and retrieval
- **Redis**: Caching layer
- **Uvicorn**: ASGI server

### Frontend
- **Next.js 14**: React framework
- **TypeScript**: Type safety
- **Tailwind CSS**: Styling
- **Framer Motion**: Animations
- **React Markdown**: Markdown rendering
- **Lucide React**: Icons

### Infrastructure
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration

## 📁 Project Structure

```
perplexity-ai-clone/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── agent_system.py         # LangChain agent with workflows
│   ├── cache_manager.py        # Redis caching logic
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile             # Backend container
│   └── .env.example           # Environment template
├── frontend/
│   ├── app/
│   │   ├── page.tsx           # Main page
│   │   ├── layout.tsx         # Root layout
│   │   └── globals.css        # Global styles
│   ├── components/
│   │   ├── Header.tsx         # Header component
│   │   ├── SearchBar.tsx      # Search input
│   │   ├── Answer.tsx         # Answer display
│   │   ├── Sources.tsx        # Source citations
│   │   └── ReasoningSteps.tsx # Reasoning process
│   ├── types/
│   │   └── index.ts           # TypeScript types
│   ├── package.json           # Node dependencies
│   ├── Dockerfile            # Frontend container
│   └── tailwind.config.js    # Tailwind configuration
├── docker-compose.yml         # Docker orchestration
├── .env.example              # Environment template
├── .gitignore               # Git ignore rules
└── README.md                # This file
```

## 🧪 Advanced Features

### Multi-Step Workflows

#### 1. Query Routing
Automatically classifies questions into categories:
- **Factual**: Specific facts or data
- **Analytical**: Analysis or comparison
- **Opinion**: Opinions or recommendations
- **Current Events**: Recent news

#### 2. Reflection
Self-critique mechanism that:
- Evaluates answer accuracy
- Checks completeness
- Verifies source citations
- Improves clarity
- Iteratively refines answers

#### 3. Voting
Generates multiple candidate answers and:
- Creates 3+ different responses
- Evaluates each candidate
- Selects the best answer
- Provides higher quality (but slower)

### Caching Strategy
- **Redis-based**: Fast, distributed caching
- **Fallback**: In-memory cache if Redis unavailable
- **TTL**: 24-hour cache expiration
- **Key Generation**: MD5 hash of normalized questions

## 🔧 Configuration

### Backend Configuration
Edit `backend/.env`:
```env
OPENAI_API_KEY=your_key
TAVILY_API_KEY=your_key
REDIS_URL=redis://localhost:6379/0
HOST=0.0.0.0
PORT=8000
```

### Frontend Configuration
Edit `frontend/.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 📊 API Endpoints

### `POST /query`
Process a user query with the intelligent agent.

**Request Body:**
```json
{
  "question": "string",
  "use_reflection": true,
  "use_voting": false,
  "max_iterations": 3
}
```

**Response:**
```json
{
  "answer": "string",
  "sources": [
    {
      "title": "string",
      "url": "string",
      "snippet": "string",
      "relevance_score": 0.95
    }
  ],
  "reasoning_steps": ["string"],
  "confidence_score": 0.85,
  "timestamp": "2025-10-02T18:00:00Z",
  "cached": false
}
```

### `GET /health`
Health check endpoint.

### `POST /clear-cache`
Clear the Redis cache.

## 🚧 Roadmap

- [ ] Add support for multiple LLM providers (Claude, DeepSeek, LLaMA)
- [ ] Implement Celery/Ray for task parallelization
- [ ] Add vector database (Pinecone/Weaviate) for semantic caching
- [ ] Implement web scraping with Playwright
- [ ] Add user authentication and query history
- [ ] Deploy to Kubernetes
- [ ] Add streaming responses
- [ ] Implement rate limiting
- [ ] Add analytics dashboard

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- Inspired by [Perplexity AI](https://www.perplexity.ai/)
- Built with [LangChain](https://www.langchain.com/)
- Powered by [OpenAI](https://openai.com/)
- Search by [Tavily](https://tavily.com/)

## 📞 Support

For issues and questions, please open an issue on GitHub.

---

**Built with ❤️ using Python, Next.js, and AI**
