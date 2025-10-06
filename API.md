# 📡 API Documentation

Complete API reference for the Intelligent Agent System.

## 🌐 Base URL

- **Development**: `http://localhost:8000`
- **Production**: `https://api.yourdomain.com`

## 🔐 Authentication

Currently, the API does not require authentication. For production, consider adding:
- API keys
- JWT tokens
- OAuth 2.0

## 📋 Endpoints

### 1. Root Endpoint

Get API information.

**Endpoint:** `GET /`

**Response:**
```json
{
  "message": "Intelligent Agent API",
  "version": "1.0.0",
  "status": "running"
}
```

**Example:**
```bash
curl http://localhost:8000/
```

---

### 2. Health Check

Check API health status.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-10-02T18:00:00.000000"
}
```

**Example:**
```bash
curl http://localhost:8000/health
```

**Status Codes:**
- `200 OK`: Service is healthy
- `503 Service Unavailable`: Service is down

---

### 3. Process Query

Process a user query with the intelligent agent.

**Endpoint:** `POST /query`

**Request Body:**
```json
{
  "question": "string",
  "use_reflection": true,
  "use_voting": false,
  "max_iterations": 3
}
```

**Parameters:**

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `question` | string | Yes | - | The question to answer |
| `use_reflection` | boolean | No | `true` | Enable self-critique mechanism |
| `use_voting` | boolean | No | `false` | Generate multiple answers and vote |
| `max_iterations` | integer | No | `3` | Maximum reflection iterations |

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
  "reasoning_steps": [
    "string"
  ],
  "confidence_score": 0.85,
  "timestamp": "2025-10-02T18:00:00.000000",
  "cached": false
}
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `answer` | string | The generated answer |
| `sources` | array | List of web sources used |
| `reasoning_steps` | array | Step-by-step reasoning process |
| `confidence_score` | float | Confidence score (0-1) |
| `timestamp` | string | ISO 8601 timestamp |
| `cached` | boolean | Whether result was cached |

**Example:**
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is artificial intelligence?",
    "use_reflection": true,
    "use_voting": false,
    "max_iterations": 3
  }'
```

**Status Codes:**
- `200 OK`: Query processed successfully
- `400 Bad Request`: Invalid request body
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server error

**Error Response:**
```json
{
  "detail": "Error message"
}
```

---

### 4. Clear Cache

Clear all cached query results.

**Endpoint:** `POST /clear-cache`

**Response:**
```json
{
  "message": "Cache cleared successfully"
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/clear-cache
```

**Status Codes:**
- `200 OK`: Cache cleared successfully
- `500 Internal Server Error`: Error clearing cache

---

## 📊 Query Processing Modes

### Basic Mode (Default)

```json
{
  "question": "Your question",
  "use_reflection": false,
  "use_voting": false
}
```

**Characteristics:**
- ⚡ Fastest response time (3-5s)
- 💰 Lowest cost
- 📊 Good for simple queries
- ✅ Single answer generation

**Use Cases:**
- Simple factual questions
- Quick lookups
- High-volume applications

---

### Reflection Mode (Recommended)

```json
{
  "question": "Your question",
  "use_reflection": true,
  "use_voting": false,
  "max_iterations": 3
}
```

**Characteristics:**
- ⚡ Medium response time (5-10s)
- 💰 Medium cost
- 📊 Self-critique for quality
- ✅ Iterative refinement

**Use Cases:**
- Complex questions
- Accuracy-critical queries
- Educational content
- Research assistance

**How it works:**
1. Generate initial answer
2. Evaluate quality (accuracy, completeness, citations)
3. If score < 0.7, regenerate
4. Repeat up to `max_iterations`
5. Return best answer

---

### Voting Mode (Highest Quality)

```json
{
  "question": "Your question",
  "use_reflection": true,
  "use_voting": true,
  "max_iterations": 3
}
```

**Characteristics:**
- ⚡ Slowest response time (10-20s)
- 💰 Highest cost (3x basic)
- 📊 Multiple candidates + voting
- ✅ Ensemble approach

**Use Cases:**
- Critical decisions
- High-stakes queries
- Maximum accuracy needed
- Low-volume, high-value queries

**How it works:**
1. Generate 3 candidate answers
2. Evaluate each candidate
3. Vote on best answer
4. Optional: Apply reflection
5. Return winning answer

---

## 🔄 Caching Behavior

### Cache Strategy

- **Key Generation**: MD5 hash of normalized question
- **TTL**: 24 hours
- **Storage**: Redis (primary), in-memory (fallback)
- **Eviction**: LRU (Least Recently Used)

### Cache Hit

```json
{
  "answer": "...",
  "cached": true,
  "timestamp": "2025-10-02T12:00:00.000000"
}
```

**Response time:** ~50-100ms

### Cache Miss

```json
{
  "answer": "...",
  "cached": false,
  "timestamp": "2025-10-02T18:00:00.000000"
}
```

**Response time:** 3-20s (depending on mode)

### Cache Invalidation

```bash
# Clear all cache
curl -X POST http://localhost:8000/clear-cache

# Cache automatically expires after 24h
```

---

## 📈 Rate Limiting

**Current:** No rate limiting (add in production)

**Recommended Production Limits:**
- Free tier: 10 requests/minute
- Paid tier: 100 requests/minute
- Enterprise: Custom limits

**Implementation:**
```python
from slowapi import Limiter

@app.post("/query")
@limiter.limit("10/minute")
async def process_query(...):
    ...
```

**Rate Limit Response:**
```json
{
  "error": "Rate limit exceeded",
  "retry_after": 60
}
```

**Status Code:** `429 Too Many Requests`

---

## 🎯 Best Practices

### 1. Question Formatting

**Good:**
```json
{
  "question": "What are the latest developments in quantum computing as of 2025?"
}
```

**Better:**
```json
{
  "question": "Explain the latest developments in quantum computing, focusing on practical applications and recent breakthroughs in 2025."
}
```

### 2. Mode Selection

| Query Type | Recommended Mode | Reason |
|------------|------------------|--------|
| Simple facts | Basic | Fast, cheap |
| Explanations | Reflection | Balanced quality/speed |
| Comparisons | Reflection | Needs accuracy |
| Critical decisions | Voting | Maximum quality |
| Current events | Reflection | Needs verification |

### 3. Error Handling

```javascript
try {
  const response = await fetch('/query', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question: userQuestion })
  });
  
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }
  
  const data = await response.json();
  // Handle success
} catch (error) {
  // Handle error
  console.error('Query failed:', error);
}
```

### 4. Timeout Handling

```javascript
const controller = new AbortController();
const timeout = setTimeout(() => controller.abort(), 30000); // 30s

try {
  const response = await fetch('/query', {
    method: 'POST',
    signal: controller.signal,
    // ... other options
  });
} catch (error) {
  if (error.name === 'AbortError') {
    console.error('Request timeout');
  }
} finally {
  clearTimeout(timeout);
}
```

---

## 📊 Response Examples

### Example 1: Simple Query

**Request:**
```json
{
  "question": "What is Python?",
  "use_reflection": false
}
```

**Response:**
```json
{
  "answer": "Python is a high-level, interpreted programming language known for its simplicity and readability. Created by Guido van Rossum and first released in 1991, Python emphasizes code readability with its notable use of significant whitespace...",
  "sources": [
    {
      "title": "Python (programming language) - Wikipedia",
      "url": "https://en.wikipedia.org/wiki/Python_(programming_language)",
      "snippet": "Python is a high-level, general-purpose programming language...",
      "relevance_score": 0.98
    }
  ],
  "reasoning_steps": [
    "Query classified as: factual",
    "Searching web for relevant information...",
    "Found 5 relevant sources",
    "Generating answer..."
  ],
  "confidence_score": 0.92,
  "timestamp": "2025-10-02T18:00:00.000000",
  "cached": false
}
```

### Example 2: Complex Query with Reflection

**Request:**
```json
{
  "question": "Compare the advantages and disadvantages of React vs Vue.js for building modern web applications",
  "use_reflection": true,
  "max_iterations": 3
}
```

**Response:**
```json
{
  "answer": "## React vs Vue.js Comparison\n\n### React Advantages:\n1. **Larger Ecosystem**: Extensive third-party libraries...\n2. **Corporate Backing**: Maintained by Meta (Facebook)...\n\n### Vue.js Advantages:\n1. **Gentler Learning Curve**: Easier for beginners...\n2. **Official Tooling**: Vue CLI and Vue Router are official...\n\n[Full detailed comparison]",
  "sources": [
    {
      "title": "React vs Vue: Which Framework to Choose in 2025",
      "url": "https://example.com/react-vs-vue",
      "snippet": "Both frameworks have their strengths...",
      "relevance_score": 0.95
    }
  ],
  "reasoning_steps": [
    "Query classified as: analytical",
    "Searching web for relevant information...",
    "Found 5 relevant sources",
    "Generating answer...",
    "Reflecting on answer quality...",
    "Refining answer (iteration 1)...",
    "Final Answer Generated"
  ],
  "confidence_score": 0.88,
  "timestamp": "2025-10-02T18:05:00.000000",
  "cached": false
}
```

---

## 🔧 Interactive API Documentation

FastAPI automatically generates interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Features:
- Try out endpoints directly
- View request/response schemas
- See example values
- Download OpenAPI spec

---

## 🐛 Common Errors

### 1. Invalid API Key

**Error:**
```json
{
  "detail": "Invalid OpenAI API key"
}
```

**Solution:** Check `OPENAI_API_KEY` in `.env`

### 2. Rate Limit (External API)

**Error:**
```json
{
  "detail": "OpenAI rate limit exceeded"
}
```

**Solution:** Wait and retry, or upgrade OpenAI plan

### 3. Timeout

**Error:**
```json
{
  "detail": "Request timeout"
}
```

**Solution:** Increase timeout or use basic mode

### 4. Invalid Question

**Error:**
```json
{
  "detail": [
    {
      "loc": ["body", "question"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

**Solution:** Ensure `question` field is provided

---

## 📚 SDKs and Client Libraries

### Python Client

```python
import requests

class IntelligentAgentClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def query(self, question, use_reflection=True, use_voting=False):
        response = requests.post(
            f"{self.base_url}/query",
            json={
                "question": question,
                "use_reflection": use_reflection,
                "use_voting": use_voting
            }
        )
        response.raise_for_status()
        return response.json()

# Usage
client = IntelligentAgentClient()
result = client.query("What is AI?")
print(result["answer"])
```

### JavaScript/TypeScript Client

```typescript
class IntelligentAgentClient {
  constructor(private baseUrl = 'http://localhost:8000') {}
  
  async query(
    question: string,
    useReflection = true,
    useVoting = false
  ): Promise<QueryResult> {
    const response = await fetch(`${this.baseUrl}/query`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        question,
        use_reflection: useReflection,
        use_voting: useVoting
      })
    });
    
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    
    return response.json();
  }
}

// Usage
const client = new IntelligentAgentClient();
const result = await client.query('What is AI?');
console.log(result.answer);
```

---

## 📊 Performance Metrics

| Metric | Value | Notes |
|--------|-------|-------|
| Avg Response Time (Basic) | 3-5s | No reflection/voting |
| Avg Response Time (Reflection) | 5-10s | With self-critique |
| Avg Response Time (Voting) | 10-20s | Multiple candidates |
| Cache Hit Response | 50-100ms | Redis lookup |
| Max Concurrent Requests | 100+ | Async FastAPI |
| Uptime Target | 99.9% | With proper deployment |

---

**For more information, visit the interactive docs at `/docs`**
