# 🏛️ System Architecture

Detailed technical architecture of the Intelligent Agent System.

## 📐 High-Level Architecture

```mermaid
graph TB
    User[User Browser] --> Frontend[Next.js Frontend<br/>Port 3000]
    Frontend --> API[FastAPI Backend<br/>Port 8000]
    API --> Cache{Redis Cache<br/>Port 6379}
    API --> Agent[LangChain Agent]
    Agent --> Router[Query Router]
    Agent --> Search[Web Search<br/>Tavily API]
    Agent --> LLM[OpenAI GPT-4]
    Agent --> Reflect[Reflection Module]
    Agent --> Vote[Voting Module]
    
    Cache -->|Hit| API
    Cache -->|Miss| Agent
    
    Router --> Search
    Search --> LLM
    LLM --> Reflect
    Reflect -->|Low Score| LLM
    Reflect -->|High Score| Response[Response]
    Vote --> LLM
```

## 🔄 Request Flow

### 1. Basic Query Flow

```
┌─────────┐
│  User   │
└────┬────┘
     │ 1. Enter question
     ▼
┌─────────────────┐
│  SearchBar.tsx  │
└────┬────────────┘
     │ 2. POST /query
     ▼
┌─────────────────┐
│   main.py       │
│  (FastAPI)      │
└────┬────────────┘
     │ 3. Check cache
     ▼
┌─────────────────┐      ┌──────────┐
│ cache_manager   │─────►│  Redis   │
└────┬────────────┘      └──────────┘
     │ 4. Cache miss
     ▼
┌─────────────────┐
│ agent_system.py │
│ (LangChain)     │
└────┬────────────┘
     │ 5. Route query
     ▼
┌─────────────────┐
│  route_query()  │
│  - Classify     │
│  - Optimize     │
└────┬────────────┘
     │ 6. Search web
     ▼
┌─────────────────┐      ┌──────────┐
│search_retrieve()│─────►│  Tavily  │
└────┬────────────┘      └──────────┘
     │ 7. Generate answer
     ▼
┌─────────────────┐      ┌──────────┐
│generate_answer()│─────►│  GPT-4   │
└────┬────────────┘      └──────────┘
     │ 8. Optional: Reflect
     ▼
┌─────────────────┐
│reflect_on_answer│
│  - Evaluate     │
│  - Score        │
│  - Refine       │
└────┬────────────┘
     │ 9. Return result
     ▼
┌─────────────────┐
│  Answer.tsx     │
│  Sources.tsx    │
│  Reasoning.tsx  │
└─────────────────┘
```

## 🧩 Component Architecture

### Backend Components

#### 1. **main.py** - API Layer
```python
Responsibilities:
- HTTP endpoint handling
- Request validation (Pydantic)
- Response formatting
- CORS middleware
- Error handling
- Cache coordination

Endpoints:
- GET  /          → API info
- GET  /health    → Health check
- POST /query     → Process query
- POST /clear-cache → Clear cache
```

#### 2. **agent_system.py** - Agent Logic
```python
Class: IntelligentAgent

Methods:
- __init__()              → Initialize LLM, tools
- route_query()           → Classify question type
- search_and_retrieve()   → Web search via Tavily
- generate_answer()       → Create answer with GPT-4
- reflect_on_answer()     → Self-critique mechanism
- voting_mechanism()      → Multi-answer generation
- process_query()         → Main orchestration

Workflows:
1. Routing → Search → Generate → Return
2. Routing → Search → Generate → Reflect → Return
3. Routing → Search → Vote → Reflect → Return
```

#### 3. **cache_manager.py** - Caching Layer
```python
Class: CacheManager

Methods:
- __init__()         → Connect to Redis
- get()              → Retrieve cached result
- set()              → Store result (24h TTL)
- clear()            → Clear all cache
- delete()           → Delete specific entry
- _generate_key()    → MD5 hash of question

Strategy:
- Primary: Redis (distributed)
- Fallback: In-memory dict
- TTL: 24 hours
- Key: MD5(normalized_question)
```

### Frontend Components

#### 1. **page.tsx** - Main Page
```typescript
State Management:
- result: QueryResult | null
- isLoading: boolean
- error: string | null

Functions:
- handleSearch() → API call to backend
- Error handling
- Loading states

Layout:
- Hero section (when empty)
- SearchBar
- Error display
- Loading animation
- Results (Answer, Sources, Reasoning)
- Example questions
```

#### 2. **SearchBar.tsx** - Search Input
```typescript
Features:
- Text input with validation
- Settings panel (collapsible)
- Reflection toggle
- Voting toggle
- Submit button
- Loading state
- Keyboard shortcuts

Props:
- onSearch: callback function
- isLoading: boolean
```

#### 3. **Answer.tsx** - Answer Display
```typescript
Features:
- Markdown rendering
- Confidence score badge
- Cache indicator
- Color-coded confidence
- Responsive layout

Props:
- answer: string
- confidenceScore: number
- cached: boolean
```

#### 4. **Sources.tsx** - Source Citations
```typescript
Features:
- Clickable source cards
- External link icons
- Relevance scores
- Snippet previews
- Hover effects

Props:
- sources: Source[]
```

#### 5. **ReasoningSteps.tsx** - Process Visualization
```typescript
Features:
- Collapsible panel
- Step-by-step display
- Numbered steps
- Smooth animations

Props:
- steps: string[]
```

## 🔐 Security Architecture

### API Key Management
```
Environment Variables (.env)
    ↓
Docker Compose / OS Environment
    ↓
Application Runtime
    ↓
Secure API Calls
```

**Never in code:**
- ✅ API keys in .env
- ✅ .env in .gitignore
- ✅ .env.example for templates
- ❌ No hardcoded keys
- ❌ No keys in git

### CORS Configuration
```python
CORSMiddleware:
- allow_origins: ["*"]  # Configure for production
- allow_credentials: True
- allow_methods: ["*"]
- allow_headers: ["*"]
```

### Input Validation
```python
Pydantic Models:
- QueryRequest
  - question: str (required)
  - use_reflection: bool (default: True)
  - use_voting: bool (default: False)
  - max_iterations: int (default: 3)
  
Automatic validation, type checking, and error messages
```

## 💾 Data Flow

### Query Processing Pipeline

```
1. INPUT VALIDATION
   ├─ Pydantic schema validation
   ├─ Type checking
   └─ Sanitization

2. CACHE CHECK
   ├─ Generate cache key (MD5)
   ├─ Query Redis
   └─ Return if hit

3. QUERY ROUTING
   ├─ Classify question type
   │  ├─ Factual
   │  ├─ Analytical
   │  ├─ Opinion
   │  └─ Current events
   └─ Optimize strategy

4. WEB SEARCH
   ├─ Tavily API call
   ├─ Retrieve top 5 results
   ├─ Extract metadata
   └─ Score relevance

5. ANSWER GENERATION
   ├─ Prepare context from sources
   ├─ Create enhanced prompt
   ├─ Call GPT-4 via LangChain
   ├─ Track reasoning steps
   └─ Generate answer

6. REFLECTION (Optional)
   ├─ Evaluate answer quality
   │  ├─ Accuracy check
   │  ├─ Completeness check
   │  ├─ Citation check
   │  └─ Clarity check
   ├─ Generate confidence score
   └─ Refine if score < 0.7

7. VOTING (Optional)
   ├─ Generate 3 candidates
   ├─ Evaluate each
   ├─ Vote on best
   └─ Return winner

8. CACHE STORAGE
   ├─ Store in Redis (24h TTL)
   └─ Fallback to memory

9. RESPONSE FORMATTING
   ├─ Format answer
   ├─ Include sources
   ├─ Add reasoning steps
   ├─ Calculate confidence
   └─ Add timestamp

10. RETURN TO CLIENT
    └─ JSON response
```

## 🔧 Technology Stack Details

### Backend Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.11+ | Core language |
| FastAPI | 0.109.0 | Web framework |
| LangChain | 0.1.4 | Agent orchestration |
| OpenAI | 1.10.0 | LLM integration |
| Tavily | 0.3.0 | Web search |
| Redis | 5.0.1 | Caching |
| Uvicorn | 0.27.0 | ASGI server |
| Pydantic | 2.5.3 | Data validation |

### Frontend Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| Next.js | 14.1.0 | React framework |
| React | 18.2.0 | UI library |
| TypeScript | 5.3.3 | Type safety |
| Tailwind CSS | 3.4.1 | Styling |
| React Markdown | 9.0.1 | Markdown rendering |
| Lucide React | 0.312.0 | Icons |
| Axios | 1.6.5 | HTTP client |

### Infrastructure

| Technology | Purpose |
|------------|---------|
| Docker | Containerization |
| Docker Compose | Multi-container orchestration |
| Redis | Distributed caching |
| Make | Task automation |

## 📊 Performance Characteristics

### Response Times (Approximate)

| Scenario | Time | Notes |
|----------|------|-------|
| Cache hit | 50-100ms | Redis lookup |
| Simple query | 3-5s | No reflection/voting |
| With reflection | 5-10s | 1-3 iterations |
| With voting | 10-20s | 3 candidates |
| Cold start | +2-3s | Container startup |

### Scalability

**Vertical Scaling:**
- Backend: CPU-bound (LLM calls)
- Frontend: Minimal resources
- Redis: Memory-bound

**Horizontal Scaling:**
- Backend: Stateless, easy to scale
- Frontend: Static, CDN-friendly
- Redis: Cluster mode available

### Caching Strategy

**Cache Hit Rate:**
- Expected: 30-50% for common queries
- TTL: 24 hours
- Eviction: LRU (Redis default)

**Cache Size:**
- Average entry: ~5-10 KB
- 1000 entries: ~5-10 MB
- Redis memory: Configure based on load

## 🔄 Deployment Architecture

### Development
```
┌──────────────┐
│   Developer  │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Docker       │
│ Compose      │
└──────┬───────┘
       │
       ├─► Backend (hot reload)
       ├─► Frontend (hot reload)
       └─► Redis (persistent)
```

### Production (Recommended)
```
┌──────────────┐
│   Users      │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│   CDN        │ (Frontend static files)
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Load         │
│ Balancer     │
└──────┬───────┘
       │
       ├─► Backend Instance 1
       ├─► Backend Instance 2
       └─► Backend Instance N
              │
              ▼
       ┌──────────────┐
       │ Redis Cloud  │
       └──────────────┘
```

## 🧪 Testing Strategy

### Unit Tests
- Backend: pytest
- Frontend: Jest + React Testing Library

### Integration Tests
- API endpoint tests
- Cache integration tests
- LangChain agent tests

### E2E Tests
- User flow testing
- Browser automation

### Manual Testing
- `test_api.py` script
- Interactive API docs (`/docs`)
- Frontend UI testing

## 📈 Monitoring & Observability

### Metrics to Track
- Request latency
- Cache hit rate
- Error rate
- API costs (OpenAI, Tavily)
- Query types distribution
- Confidence score distribution

### Logging
- Request/response logging
- Error logging
- Agent reasoning steps
- Cache operations

### Health Checks
- `/health` endpoint
- Redis connectivity
- API key validity

## 🚀 Future Architecture Enhancements

1. **Message Queue**: Add Celery/RabbitMQ for async processing
2. **Vector DB**: Add Pinecone for semantic caching
3. **API Gateway**: Add rate limiting, authentication
4. **Monitoring**: Add Prometheus + Grafana
5. **Tracing**: Add OpenTelemetry
6. **CDN**: Add CloudFlare for frontend
7. **Database**: Add PostgreSQL for query history
8. **Kubernetes**: Add K8s manifests for orchestration

---

**Architecture designed for scalability, maintainability, and performance.**
