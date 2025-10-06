# 🚀 Deployment Guide

Complete guide for deploying the Intelligent Agent System to production.

## 📋 Pre-Deployment Checklist

- [ ] API keys obtained (OpenAI, Tavily)
- [ ] Domain name configured (if applicable)
- [ ] SSL certificates ready
- [ ] Database/Redis hosting selected
- [ ] Monitoring tools set up
- [ ] Budget allocated for API costs
- [ ] Backup strategy defined

## 🌐 Deployment Options

### Option 1: Docker Compose (Simple VPS)

**Best for:** Small to medium deployments, single server

**Providers:** DigitalOcean, Linode, AWS EC2, Google Cloud VM

#### Step 1: Prepare Server

```bash
# SSH into your server
ssh user@your-server-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Verify installation
docker --version
docker-compose --version
```

#### Step 2: Deploy Application

```bash
# Clone repository
git clone <your-repo-url>
cd perplexity-ai-clone

# Create production .env
cp .env.example .env
nano .env  # Add your API keys

# Update docker-compose for production
nano docker-compose.yml
# Change ports if needed
# Add restart policies
# Configure resource limits

# Start services
docker-compose up -d

# Check status
docker-compose ps
docker-compose logs -f
```

#### Step 3: Configure Nginx (Reverse Proxy)

```bash
# Install Nginx
sudo apt install nginx -y

# Create Nginx config
sudo nano /etc/nginx/sites-available/intelligent-agent
```

Add this configuration:

```nginx
# Backend API
server {
    listen 80;
    server_name api.yourdomain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

# Frontend
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/intelligent-agent /etc/nginx/sites-enabled/

# Test configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
```

#### Step 4: Add SSL with Let's Encrypt

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Get SSL certificates
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
sudo certbot --nginx -d api.yourdomain.com

# Auto-renewal is configured automatically
# Test renewal
sudo certbot renew --dry-run
```

---

### Option 2: Vercel (Frontend) + Railway (Backend)

**Best for:** Quick deployment, automatic scaling

#### Frontend to Vercel

```bash
# Install Vercel CLI
npm i -g vercel

# Navigate to frontend
cd frontend

# Deploy
vercel

# Follow prompts:
# - Link to project
# - Set environment variables:
#   NEXT_PUBLIC_API_URL=https://your-backend-url.railway.app

# Production deployment
vercel --prod
```

**Environment Variables in Vercel:**
- `NEXT_PUBLIC_API_URL`: Your backend URL

#### Backend to Railway

1. **Create Railway Account**: https://railway.app
2. **New Project** → **Deploy from GitHub**
3. **Select Repository**: perplexity-ai-clone
4. **Configure Service**:
   - Root Directory: `/backend`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

5. **Add Environment Variables**:
   ```
   OPENAI_API_KEY=sk-...
   TAVILY_API_KEY=tvly-...
   REDIS_URL=redis://...
   ```

6. **Add Redis**:
   - Click "New" → "Database" → "Redis"
   - Copy connection URL to `REDIS_URL`

7. **Deploy**: Railway auto-deploys on git push

---

### Option 3: AWS (Production Scale)

**Best for:** Enterprise deployments, high traffic

#### Architecture

```
CloudFront (CDN)
    ↓
S3 (Frontend Static Files)

Route 53 (DNS)
    ↓
ALB (Load Balancer)
    ↓
ECS Fargate (Backend Containers)
    ↓
ElastiCache (Redis)
```

#### Step 1: Frontend to S3 + CloudFront

```bash
# Build frontend
cd frontend
npm run build
npm run export  # or next export

# Install AWS CLI
pip install awscli

# Configure AWS
aws configure

# Create S3 bucket
aws s3 mb s3://your-frontend-bucket

# Upload files
aws s3 sync out/ s3://your-frontend-bucket --acl public-read

# Create CloudFront distribution (via AWS Console)
# Point to S3 bucket
# Configure custom domain
# Enable HTTPS
```

#### Step 2: Backend to ECS Fargate

```bash
# Build and push Docker image
aws ecr create-repository --repository-name intelligent-agent-backend

# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build image
docker build -t intelligent-agent-backend ./backend

# Tag image
docker tag intelligent-agent-backend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/intelligent-agent-backend:latest

# Push image
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/intelligent-agent-backend:latest
```

**Create ECS Service** (via AWS Console):
1. Create ECS Cluster
2. Create Task Definition
3. Configure Container (use ECR image)
4. Set environment variables
5. Create Service with ALB
6. Configure auto-scaling

#### Step 3: Redis with ElastiCache

```bash
# Create ElastiCache cluster (via AWS Console)
# - Engine: Redis
# - Node type: cache.t3.micro (start small)
# - Number of nodes: 1 (or more for HA)

# Get connection endpoint
# Update ECS task environment variable:
# REDIS_URL=redis://your-elasticache-endpoint:6379/0
```

---

### Option 4: Google Cloud Platform

**Best for:** Google ecosystem integration

#### Frontend to Cloud Storage + Cloud CDN

```bash
# Install gcloud CLI
curl https://sdk.cloud.google.com | bash

# Initialize
gcloud init

# Build frontend
cd frontend
npm run build

# Create bucket
gsutil mb gs://your-frontend-bucket

# Upload files
gsutil -m cp -r out/* gs://your-frontend-bucket

# Make public
gsutil iam ch allUsers:objectViewer gs://your-frontend-bucket

# Enable Cloud CDN (via Console)
```

#### Backend to Cloud Run

```bash
# Build and deploy
cd backend

# Deploy to Cloud Run
gcloud run deploy intelligent-agent-backend \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars OPENAI_API_KEY=sk-...,TAVILY_API_KEY=tvly-...

# Get service URL
gcloud run services describe intelligent-agent-backend --region us-central1
```

#### Redis with Memorystore

```bash
# Create Redis instance
gcloud redis instances create intelligent-agent-cache \
  --size=1 \
  --region=us-central1 \
  --redis-version=redis_6_x

# Get connection info
gcloud redis instances describe intelligent-agent-cache --region=us-central1
```

---

## 🔒 Production Security

### Environment Variables

**Never commit:**
```bash
# ❌ Bad
OPENAI_API_KEY=sk-123456 # in code

# ✅ Good
OPENAI_API_KEY=${OPENAI_API_KEY} # from environment
```

### API Key Rotation

```bash
# 1. Generate new key
# 2. Update in deployment platform
# 3. Test with new key
# 4. Revoke old key
```

### Rate Limiting

Add to `main.py`:

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/query")
@limiter.limit("10/minute")  # 10 requests per minute
async def process_query(request: Request, query: QueryRequest):
    # ... existing code
```

### CORS Configuration

Update for production:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://yourdomain.com",
        "https://www.yourdomain.com"
    ],  # Specific domains only
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

### HTTPS Only

```python
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware

# Add in production
if os.getenv("ENVIRONMENT") == "production":
    app.add_middleware(HTTPSRedirectMiddleware)
```

---

## 📊 Monitoring & Logging

### Application Monitoring

**Sentry Integration:**

```bash
# Install
pip install sentry-sdk[fastapi]
```

```python
# In main.py
import sentry_sdk

sentry_sdk.init(
    dsn="your-sentry-dsn",
    traces_sample_rate=1.0,
)
```

### Logging

```python
# Configure logging
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
```

### Metrics

**Prometheus Integration:**

```bash
pip install prometheus-fastapi-instrumentator
```

```python
from prometheus_fastapi_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app)
```

---

## 💰 Cost Optimization

### API Costs

**OpenAI GPT-4:**
- Input: $0.03 per 1K tokens
- Output: $0.06 per 1K tokens
- Average query: ~$0.01-0.05

**Strategies:**
1. ✅ Enable caching (24h TTL)
2. ✅ Use GPT-3.5-turbo for simple queries
3. ✅ Implement rate limiting
4. ✅ Monitor usage with OpenAI dashboard

**Tavily:**
- Free: 1000 searches/month
- Paid: $0.001 per search

**Redis:**
- Railway: Free tier available
- AWS ElastiCache: ~$15/month (t3.micro)
- Redis Cloud: Free tier 30MB

### Infrastructure Costs

**Small Deployment (1000 users/day):**
- VPS (DigitalOcean): $12/month
- Domain: $12/year
- SSL: Free (Let's Encrypt)
- **Total: ~$15/month + API costs**

**Medium Deployment (10,000 users/day):**
- Railway/Vercel: ~$20-50/month
- Redis Cloud: ~$10/month
- **Total: ~$30-60/month + API costs**

**Large Deployment (100,000+ users/day):**
- AWS/GCP: $200-500/month
- ElastiCache: $50-100/month
- CloudFront: $20-50/month
- **Total: ~$300-700/month + API costs**

---

## 🔄 CI/CD Pipeline

### GitHub Actions

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  deploy-backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Deploy to Railway
        uses: bervProject/railway-deploy@main
        with:
          railway_token: ${{ secrets.RAILWAY_TOKEN }}
          service: backend

  deploy-frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Deploy to Vercel
        uses: amondnet/vercel-action@v20
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.ORG_ID }}
          vercel-project-id: ${{ secrets.PROJECT_ID }}
```

---

## 🧪 Pre-Production Testing

```bash
# 1. Load testing
pip install locust

# Create locustfile.py
# Run: locust -f locustfile.py

# 2. Security scanning
docker run --rm -v $(pwd):/zap/wrk/:rw \
  owasp/zap2docker-stable zap-baseline.py \
  -t http://your-api-url

# 3. Performance testing
ab -n 1000 -c 10 http://your-api-url/health
```

---

## 📋 Post-Deployment Checklist

- [ ] SSL certificates installed and working
- [ ] Environment variables configured
- [ ] Database/Redis connected
- [ ] Health checks passing
- [ ] Monitoring/logging active
- [ ] Backups configured
- [ ] Rate limiting enabled
- [ ] CORS properly configured
- [ ] Error tracking setup (Sentry)
- [ ] Domain DNS configured
- [ ] CDN configured (if applicable)
- [ ] Auto-scaling rules set
- [ ] Cost alerts configured
- [ ] Documentation updated
- [ ] Team notified

---

## 🆘 Troubleshooting Production Issues

### High Latency
1. Check Redis connection
2. Review API response times
3. Enable caching
4. Scale horizontally

### High Costs
1. Review OpenAI usage
2. Check cache hit rate
3. Implement rate limiting
4. Use cheaper models for simple queries

### Errors
1. Check logs: `docker-compose logs -f`
2. Verify API keys
3. Check Redis connectivity
4. Review Sentry errors

### Downtime
1. Check health endpoint
2. Verify container status
3. Check resource limits
4. Review error logs

---

## 📚 Additional Resources

- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [Next.js Deployment](https://nextjs.org/docs/deployment)
- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)
- [AWS ECS Guide](https://docs.aws.amazon.com/ecs/)
- [Vercel Documentation](https://vercel.com/docs)
- [Railway Documentation](https://docs.railway.app/)

---

**Ready for production! 🚀**
