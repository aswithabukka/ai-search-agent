# 🛠️ Setup Guide

Complete setup instructions for the Intelligent Agent System.

## 📋 Prerequisites Checklist

- [ ] Python 3.11 or higher installed
- [ ] Node.js 18 or higher installed
- [ ] Docker and Docker Compose installed (optional but recommended)
- [ ] OpenAI API account and key
- [ ] Tavily API account and key
- [ ] Redis installed (optional, for local development)

## 🔑 Getting API Keys

### OpenAI API Key

1. Go to https://platform.openai.com/
2. Sign up or log in
3. Navigate to API Keys section
4. Click "Create new secret key"
5. Copy the key (starts with `sk-`)
6. **Important**: You'll need billing set up and credits in your account

**Cost Estimate**: ~$0.01-0.05 per query with GPT-4

### Tavily API Key

1. Go to https://tavily.com/
2. Sign up for an account
3. Navigate to API Keys
4. Copy your API key (starts with `tvly-`)
5. Free tier includes 1000 searches/month

## 🚀 Installation Steps

### Step 1: Clone and Setup Environment

```bash
# Clone the repository
git clone <your-repo-url>
cd perplexity-ai-clone

# Copy environment template
cp .env.example .env

# Edit .env and add your API keys
nano .env  # or use your preferred editor
```

Your `.env` should look like:
```env
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx
TAVILY_API_KEY=tvly-xxxxxxxxxxxxx
REDIS_URL=redis://localhost:6379/0
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Step 2: Choose Your Setup Method

#### Option A: Docker (Easiest)

```bash
# Make startup script executable
chmod +x start.sh

# Start all services
./start.sh

# Or manually with docker-compose
docker-compose up -d
```

**Services will be available at:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Redis: localhost:6379

**Useful Docker Commands:**
```bash
# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Restart services
docker-compose restart

# Stop services
docker-compose down

# Rebuild after code changes
docker-compose up -d --build
```

#### Option B: Local Development

**Backend Setup:**

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with your API keys

# Start Redis (optional but recommended)
# Option 1: Docker
docker run -d -p 6379:6379 redis:7-alpine

# Option 2: Local installation
# macOS
brew install redis
redis-server

# Ubuntu/Debian
sudo apt install redis-server
sudo systemctl start redis

# Run the backend
uvicorn main:app --reload
```

**Frontend Setup:**

```bash
cd frontend

# Install dependencies
npm install

# Create environment file
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Run development server
npm run dev
```

## ✅ Verification

### Test Backend

```bash
# Health check
curl http://localhost:8000/health

# Test query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is artificial intelligence?",
    "use_reflection": true,
    "use_voting": false
  }'
```

### Test Frontend

1. Open http://localhost:3000 in your browser
2. You should see the search interface
3. Try asking a question
4. Verify you get an answer with sources

## 🐛 Troubleshooting

### Backend Issues

**Error: "OPENAI_API_KEY not found"**
- Ensure `.env` file exists in `backend/` directory
- Check that the key starts with `sk-`
- Verify no extra spaces in the `.env` file

**Error: "TAVILY_API_KEY not found"**
- Ensure you've added the Tavily API key to `.env`
- Check that the key starts with `tvly-`

**Error: "Redis connection failed"**
- The system will fall back to in-memory cache
- To use Redis, ensure it's running: `redis-cli ping` should return `PONG`
- Check `REDIS_URL` in `.env`

**Error: "Module not found"**
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt` again

### Frontend Issues

**Error: "Cannot connect to backend"**
- Verify backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env.local`
- Check browser console for CORS errors

**Error: "Module not found"**
- Delete `node_modules/` and `.next/`
- Run `npm install` again
- Clear npm cache: `npm cache clean --force`

**Port 3000 already in use**
```bash
# Kill process on port 3000
lsof -ti:3000 | xargs kill -9

# Or use a different port
npm run dev -- -p 3001
```

### Docker Issues

**Error: "Port already in use"**
```bash
# Check what's using the port
lsof -i :8000
lsof -i :3000

# Stop conflicting services
docker-compose down
```

**Error: "Cannot connect to Docker daemon"**
- Ensure Docker Desktop is running
- Check Docker status: `docker ps`

**Containers keep restarting**
```bash
# Check logs
docker-compose logs backend
docker-compose logs frontend

# Common issue: Missing API keys
# Ensure .env file has valid keys
```

## 🔧 Development Tips

### Hot Reload

Both backend and frontend support hot reload:
- **Backend**: Changes to `.py` files auto-reload
- **Frontend**: Changes to `.tsx` files auto-reload

### Debugging

**Backend Debugging:**
```python
# Add print statements
print(f"Debug: {variable}")

# Or use logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

**Frontend Debugging:**
```typescript
// Browser console
console.log('Debug:', variable)

// React DevTools
// Install: https://react.dev/learn/react-developer-tools
```

### Testing API Endpoints

Use the interactive API documentation:
http://localhost:8000/docs

Or use tools like:
- **Postman**: https://www.postman.com/
- **Insomnia**: https://insomnia.rest/
- **curl**: Command line tool

## 📊 Monitoring

### Check System Status

```bash
# Backend health
curl http://localhost:8000/health

# Redis status
redis-cli ping

# Docker containers
docker-compose ps

# View resource usage
docker stats
```

### Clear Cache

```bash
# Via API
curl -X POST http://localhost:8000/clear-cache

# Via Redis CLI
redis-cli FLUSHDB
```

## 🚀 Production Deployment

### Environment Variables for Production

```env
# Use production-grade API keys
OPENAI_API_KEY=sk-prod-xxxxx
TAVILY_API_KEY=tvly-prod-xxxxx

# Use managed Redis (e.g., Redis Cloud, AWS ElastiCache)
REDIS_URL=redis://production-redis:6379/0

# Use production domain
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

### Security Checklist

- [ ] Never commit `.env` files
- [ ] Use environment variables for all secrets
- [ ] Enable HTTPS in production
- [ ] Set up rate limiting
- [ ] Configure CORS properly
- [ ] Use managed Redis with authentication
- [ ] Monitor API usage and costs
- [ ] Set up logging and error tracking

## 📚 Next Steps

1. ✅ Complete setup and verify everything works
2. 📖 Read the main [README.md](README.md) for usage instructions
3. 🧪 Try different query types and options
4. 🎨 Customize the UI to your preferences
5. 🔧 Explore the code and add features

## 💡 Tips for Best Results

1. **Use Reflection**: Enables self-critique for better answers
2. **Be Specific**: More specific questions get better answers
3. **Check Sources**: Always verify information from sources
4. **Monitor Costs**: GPT-4 queries cost money, use caching
5. **Experiment**: Try different settings to see what works best

## 🆘 Getting Help

If you encounter issues:

1. Check this guide's troubleshooting section
2. Review logs: `docker-compose logs -f`
3. Check API key validity
4. Verify all services are running
5. Open an issue on GitHub with:
   - Error messages
   - Steps to reproduce
   - System information
   - Logs (remove API keys!)

---

**Happy Building! 🚀**
