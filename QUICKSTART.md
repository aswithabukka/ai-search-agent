# ⚡ Quick Start Guide

Get up and running in 5 minutes!

## 🎯 Prerequisites

You need:
1. **OpenAI API Key** - Get it at https://platform.openai.com/api-keys
2. **Tavily API Key** - Get it at https://tavily.com (free tier available)
3. **Docker** (recommended) or Python 3.11+ and Node.js 18+

## 🚀 Fast Setup (Docker)

```bash
# 1. Navigate to project
cd perplexity-ai-clone

# 2. Create environment file
cp .env.example .env

# 3. Edit .env and add your API keys
nano .env  # or use any text editor

# Add these lines:
# OPENAI_API_KEY=sk-your-key-here
# TAVILY_API_KEY=tvly-your-key-here

# 4. Start everything
docker-compose up -d

# 5. Open in browser
# Frontend: http://localhost:3000
# API Docs: http://localhost:8000/docs
```

That's it! 🎉

## 🧪 Test It

```bash
# Test the API
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is AI?", "use_reflection": true}'

# Or use the test script
cd backend
python test_api.py
```

## 🛑 Stop Services

```bash
docker-compose down
```

## 📖 Next Steps

- Read [SETUP.md](SETUP.md) for detailed setup instructions
- Read [README.md](README.md) for full documentation
- Try different queries and explore the features!

## 💡 Example Queries

Try asking:
- "What are the latest developments in AI?"
- "Explain quantum computing in simple terms"
- "Compare Python and JavaScript for web development"
- "What is the current state of climate change?"

## ⚙️ Configuration Options

In the UI, you can toggle:
- **Reflection**: Self-critique to improve answers (recommended)
- **Voting**: Generate multiple answers and pick the best (slower but higher quality)

## 🐛 Troubleshooting

**Backend won't start?**
- Check your API keys in `.env`
- Make sure ports 8000, 3000, and 6379 are free

**"Module not found" errors?**
- Run: `docker-compose down && docker-compose up -d --build`

**Need help?**
- Check [SETUP.md](SETUP.md) troubleshooting section
- View logs: `docker-compose logs -f`

---

**Happy querying! 🚀**
