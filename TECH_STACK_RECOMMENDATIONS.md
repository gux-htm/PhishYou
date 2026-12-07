# PhishYou: Technology Stack Recommendations & Comparisons
## Making Enterprise-Grade Technology Choices

**Purpose:** Help you make informed decisions about technology choices for enterprise-grade PhishYou deployment.

---

## 🎯 TECHNOLOGY DECISION MATRIX

### 1. LLM Provider Selection

| Provider | Pros | Cons | Cost | Recommendation |
|----------|------|------|------|----------------|
| **OpenAI GPT-4** | ✅ Best quality<br>✅ Most reliable<br>✅ Great docs<br>✅ Function calling | ❌ Most expensive<br>❌ Rate limits<br>❌ US-based only | $0.03/1K tokens | **PRIMARY** for production |
| **Alibaba Qwen** | ✅ Cheaper<br>✅ Multi-lingual (Urdu)<br>✅ Hackathon sponsor<br>✅ Good for demo | ❌ Less documentation<br>❌ Lower quality<br>❌ API stability | $0.01/1K tokens | **DEMO** for hackathon |
| **Anthropic Claude** | ✅ Better safety<br>✅ Longer context<br>✅ High quality | ❌ Expensive<br>❌ Slower | $0.025/1K tokens | **ALTERNATIVE** |
| **Llama 3 (Self-hosted)** | ✅ Free<br>✅ No API limits<br>✅ Privacy | ❌ Need GPU<br>❌ Lower quality<br>❌ Maintenance | GPU costs | **OFFLINE** testing |

**RECOMMENDATION:**
- **Development:** Start with OpenAI GPT-4 (easiest, best docs)
- **Hackathon Demo:** Use Qwen to show Alibaba integration
- **Production:** OpenAI GPT-4 with Qwen as fallback for cost optimization
- **Enterprise:** Offer customer choice + self-hosted Llama 3 option

**Implementation:**
```python
# backend/services/llm_service.py
class LLMService:
    def __init__(self, provider: str = "openai"):
        if provider == "openai":
            self.client = OpenAI()
        elif provider == "qwen":
            self.client = QwenAPI()
        elif provider == "anthropic":
            self.client = Anthropic()
        
    async def generate_response(self, messages: List, **kwargs):
        # Abstract interface, works with any provider
        pass
```

---

### 2. Voice Synthesis Provider

| Provider | Quality | Cost | Languages | Recommendation |
|----------|---------|------|-----------|----------------|
| **ElevenLabs** | ⭐⭐⭐⭐⭐ | $$$$ | 29 languages | **BEST** for production |
| **Alibaba Qwen TTS** | ⭐⭐⭐ | $ | Multi-lingual | **DEMO** for hackathon |
| **Azure TTS** | ⭐⭐⭐⭐ | $$ | 75 languages | **ENTERPRISE** option |
| **Google Cloud TTS** | ⭐⭐⭐⭐ | $$ | 220+ voices | **ALTERNATIVE** |
| **AWS Polly** | ⭐⭐⭐ | $$ | 60+ voices | **BUDGET** option |

**RECOMMENDATION:**
- **Hackathon:** Qwen TTS (show Alibaba integration)
- **Production:** ElevenLabs (best realism, worth the cost for phishing sim)
- **Enterprise:** Azure TTS (enterprise customers already use Azure)

**Quality Comparison:**
```
ElevenLabs:   "Sounds like a real person" ✅
Azure TTS:    "Sounds professional but synthetic"
Qwen TTS:     "Sounds robotic, but understandable"
AWS Polly:    "Clearly robotic"
```

**Cost Comparison (per 1M characters):**
- ElevenLabs: $30 (Professional tier)
- Azure: $16
- Google: $16
- AWS: $16
- Qwen: $5-10 (estimated)

---

### 3. Email Delivery Service

| Provider | Reliability | Cost | Features | Recommendation |
|----------|-------------|------|----------|----------------|
| **SendGrid** | ⭐⭐⭐⭐⭐ | $$ | Best deliverability, templates | **PRIMARY** |
| **AWS SES** | ⭐⭐⭐⭐ | $ | Cheap, scalable | **BUDGET** option |
| **Mailgun** | ⭐⭐⭐⭐ | $$ | Developer-friendly | **ALTERNATIVE** |
| **Postmark** | ⭐⭐⭐⭐⭐ | $$$ | Best UI, support | **PREMIUM** |

**RECOMMENDATION:** **SendGrid**
- Best balance of features, cost, and reliability
- Excellent API documentation
- Built-in click tracking
- Template engine
- Used by 80K+ businesses

**Free Tier:**
- SendGrid: 100 emails/day (sufficient for development)
- AWS SES: 62,000 emails/month (if using EC2)

**Production Pricing:**
- SendGrid: $15/month (40K emails)
- AWS SES: $0.10/1000 emails (cheapest)
- Mailgun: $35/month (50K emails)

---

### 4. SMS & WhatsApp Platform

| Provider | SMS | WhatsApp | Voice | Cost | Recommendation |
|----------|-----|----------|-------|------|----------------|
| **Twilio** | ✅ | ✅ | ✅ | $$ | **BEST** all-in-one |
| **Vonage (Nexmo)** | ✅ | ✅ | ✅ | $ | **CHEAPER** |
| **MessageBird** | ✅ | ✅ | ✅ | $$ | **ALTERNATIVE** |
| **AWS SNS** | ✅ | ❌ | ❌ | $ | **BUDGET** SMS only |

**RECOMMENDATION:** **Twilio**
- Industry standard
- Excellent documentation
- All channels in one API
- WhatsApp Business API approved partner
- Voice synthesis integration

**Pricing:**
- **SMS:** $0.0075/message (outbound)
- **WhatsApp:** $0.005/message (business-initiated)
- **Voice:** $0.013/minute

**WhatsApp Requirements:**
- Need Meta Business Account
- Message templates must be pre-approved
- Takes 1-2 weeks for approval
- Must comply with WhatsApp Commerce Policy

**Alternative for Hackathon Demo:**
- Use personal WhatsApp Web automation (not production-ready)
- Or mock the WhatsApp UI in frontend

---

### 5. Database Selection

| Database | Use Case | Pros | Cons | Recommendation |
|----------|----------|------|------|----------------|
| **PostgreSQL** | Primary DB | ✅ Proven, ACID, JSON support | ❌ Harder to scale horizontally | **PRIMARY** ✅ |
| **MongoDB** | Document storage | ✅ Flexible schema | ❌ No ACID guarantees | **NO** ❌ |
| **MySQL** | Alternative | ✅ Popular, fast | ❌ Weaker JSON support | **ALTERNATIVE** |
| **Redis** | Cache + Queue | ✅ Fast, simple | ❌ In-memory only | **CACHE LAYER** ✅ |
| **Elasticsearch** | Search + Analytics | ✅ Powerful search | ❌ Complex setup | **FUTURE** |

**RECOMMENDATION:** **PostgreSQL** (you already have this ✅)
- Best choice for enterprise applications
- ACID compliance (critical for audit logs)
- Excellent JSON/JSONB support (flexible schema)
- Mature ecosystem
- Great for 100K-1M records (your scale)

**PostgreSQL Extensions to Enable:**
```sql
-- Enable UUID support
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable full-text search
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Enable JSON functions
-- (built-in, no extension needed)
```

**When to Add Redis:**
- Cache campaign configurations
- Store real-time metrics
- Session management
- Message queue for background jobs

---

### 6. Frontend State Management

| Solution | Complexity | Use Case | Recommendation |
|----------|------------|----------|----------------|
| **React Context** | Simple | Small apps, < 10 components | **CURRENT** ✅ |
| **Zustand** | Simple | Medium apps, < 50 components | **UPGRADE** |
| **Redux Toolkit** | Medium | Large apps, complex state | **ENTERPRISE** |
| **Jotai/Recoil** | Medium | Atomic state | **ALTERNATIVE** |
| **TanStack Query** | Medium | Server state | **RECOMMENDED** ✅ |

**RECOMMENDATION:**
- **Current (OK):** React Context for auth and basic state
- **Add:** **TanStack Query** (React Query) for server data
- **Don't need:** Redux (overkill for your app)

**Why TanStack Query?**
```tsx
// Without TanStack Query (manual)
const [campaigns, setCampaigns] = useState([]);
const [loading, setLoading] = useState(true);
const [error, setError] = useState(null);

useEffect(() => {
  fetch('/api/campaigns')
    .then(res => res.json())
    .then(setCampaigns)
    .catch(setError)
    .finally(() => setLoading(false));
}, []);

// With TanStack Query (automatic caching, refetch, error handling)
const { data: campaigns, isLoading, error } = useQuery({
  queryKey: ['campaigns'],
  queryFn: () => fetch('/api/campaigns').then(r => r.json())
});
```

**Benefits:**
- Automatic caching
- Background refetching
- Optimistic updates
- Infinite scrolling
- Request deduplication

---

### 7. Background Task Processing

| Solution | Use Case | Complexity | Recommendation |
|----------|----------|------------|----------------|
| **Celery** | Python standard | Medium | **RECOMMENDED** ✅ |
| **RQ (Redis Queue)** | Simple tasks | Simple | **SIMPLER** option |
| **Dramatiq** | Modern alternative | Medium | **ALTERNATIVE** |
| **AWS Lambda** | Serverless | Low (but $$$) | **CLOUD-NATIVE** |

**RECOMMENDATION:** **Celery** with Redis broker
- Industry standard for Python
- Proven at scale
- Supports periodic tasks (cron jobs)
- Retry logic built-in
- Works with FastAPI

**Use Cases in PhishYou:**
```python
# backend/tasks/campaign_tasks.py
from celery import Celery

celery = Celery('phishyou', broker='redis://localhost:6379/0')

@celery.task
def send_campaign_email(campaign_id: str, target_id: str):
    # Send email asynchronously
    pass

@celery.task
def generate_aar_report(campaign_id: str):
    # Generate AAR in background
    pass

@celery.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    # Check for expired campaigns every hour
    sender.add_periodic_task(3600.0, check_expired_campaigns.s())
```

**Alternative: RQ (simpler)**
```python
from redis import Redis
from rq import Queue

q = Queue(connection=Redis())
job = q.enqueue(send_email, campaign_id, target_id)
```

---

### 8. Real-Time Communication

| Solution | Use Case | Complexity | Recommendation |
|----------|----------|------------|----------------|
| **WebSockets (FastAPI)** | Native | Simple | **RECOMMENDED** ✅ |
| **Socket.IO** | Cross-platform | Medium | **ALTERNATIVE** |
| **Server-Sent Events (SSE)** | One-way updates | Simple | **SIMPLER** option |
| **Polling** | Legacy browsers | Very simple | **FALLBACK** |

**RECOMMENDATION:** **WebSockets** (FastAPI has built-in support)

**Implementation:**
```python
# backend/routers/campaigns.py
from fastapi import WebSocket

@router.websocket("/ws/campaigns/{campaign_id}")
async def campaign_live_feed(
    websocket: WebSocket,
    campaign_id: str
):
    await websocket.accept()
    
    try:
        while True:
            # Send real-time updates
            data = get_campaign_metrics(campaign_id)
            await websocket.send_json(data)
            await asyncio.sleep(1)
    except:
        await websocket.close()
```

```tsx
// frontend/src/hooks/useCampaignLive.ts
const useCampaignLive = (campaignId: string) => {
  const [metrics, setMetrics] = useState({});
  
  useEffect(() => {
    const ws = new WebSocket(`ws://localhost:8000/ws/campaigns/${campaignId}`);
    
    ws.onmessage = (event) => {
      setMetrics(JSON.parse(event.data));
    };
    
    return () => ws.close();
  }, [campaignId]);
  
  return metrics;
};
```

---

### 9. API Documentation

| Solution | Auto-generated | Interactive | Recommendation |
|----------|----------------|-------------|----------------|
| **Swagger (OpenAPI)** | ✅ | ✅ | **BUILT-IN** ✅ |
| **Redoc** | ✅ | ❌ | **ALTERNATIVE** view |
| **Postman** | ❌ | ✅ | **TEAM** testing |

**RECOMMENDATION:** **Swagger/OpenAPI** (FastAPI has this built-in)
- Automatic from your Pydantic schemas
- Interactive "Try it out" interface
- Export to Postman
- Client SDK generation

**Access:**
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI JSON: `http://localhost:8000/openapi.json`

**Enhance your docs:**
```python
@router.post("/campaigns/", response_model=CampaignResponse)
async def create_campaign(
    campaign: CampaignCreate,
    current_user: User = Depends(get_current_user)
):
    """
    Create a new phishing simulation campaign.
    
    **Required permissions:** `create_campaigns`
    
    **Request body:**
    - `name`: Campaign name (3-255 characters)
    - `tier`: Persistence level (A=Aggressive, B=Balanced, C=Cautious)
    - `target_ids`: List of target UUIDs
    - `due_date`: Campaign end date
    - `authorization_documented`: Must be true before starting
    
    **Returns:** Created campaign with ID and metadata
    """
    pass
```

---

### 10. Monitoring & Observability

| Solution | Type | Cost | Complexity | Recommendation |
|----------|------|------|------------|----------------|
| **Sentry** | Error tracking | $ | Simple | **ERRORS** ✅ |
| **Datadog** | Full stack APM | $$$$ | Complex | **ENTERPRISE** |
| **New Relic** | APM | $$$ | Medium | **ALTERNATIVE** |
| **CloudWatch** | AWS native | $ | Simple | **AWS** only |
| **Prometheus + Grafana** | Self-hosted | Free | Complex | **OPEN SOURCE** |

**RECOMMENDATION (Startup/FYP):**
- **Errors:** Sentry (free for 5K events/month)
- **Logs:** Logtail or AWS CloudWatch
- **Metrics:** Prometheus + Grafana (self-hosted)

**RECOMMENDATION (Enterprise):**
- **Full stack:** Datadog (worth the cost, saves hours of debugging)

**Quick Win: Add Sentry**
```python
# backend/main.py
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastAPIIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[FastAPIIntegration()],
    traces_sample_rate=0.1,  # 10% of requests
    environment="production"
)
```

```bash
pip install sentry-sdk
```

**Benefits:**
- Automatic error tracking
- Stack traces with context
- Performance monitoring
- Release tracking
- Slack/email alerts

---

### 11. CI/CD Pipeline

| Solution | Ease | Features | Cost | Recommendation |
|----------|------|----------|------|----------------|
| **GitHub Actions** | ⭐⭐⭐⭐⭐ | Built-in, YAML | Free | **BEST** ✅ |
| **GitLab CI** | ⭐⭐⭐⭐ | Similar to GH | Free | **ALTERNATIVE** |
| **CircleCI** | ⭐⭐⭐ | Good UI | $ | **PAID** |
| **Jenkins** | ⭐⭐ | Self-hosted | Free | **LEGACY** |

**RECOMMENDATION:** **GitHub Actions**
- Free for public repos
- 2000 minutes/month for private repos
- YAML configuration
- Huge marketplace of actions

**Example Pipeline:**
```yaml
# .github/workflows/ci.yml
name: CI/CD Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test-backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
      - name: Run tests
        run: |
          cd backend
          pytest tests/ -v
  
  test-frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '20'
      - name: Install dependencies
        run: |
          cd frontend
          npm ci
      - name: Run tests
        run: |
          cd frontend
          npm test
          npm run build
  
  deploy:
    needs: [test-backend, test-frontend]
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to production
        run: |
          # Deploy to AWS/Cloud
          echo "Deploying..."
```

---

### 12. Cloud Provider Selection

| Provider | Pros | Cons | Cost | Recommendation |
|----------|------|------|------|----------------|
| **AWS** | ✅ Most mature<br>✅ Best services<br>✅ Enterprise standard | ❌ Complex<br>❌ Expensive | $$$$ | **ENTERPRISE** ✅ |
| **Google Cloud** | ✅ Good AI/ML tools<br>✅ Simpler than AWS | ❌ Less mature<br>❌ Fewer services | $$$ | **AI-FOCUSED** |
| **Azure** | ✅ Microsoft ecosystem<br>✅ Good for enterprises | ❌ Confusing UI<br>❌ Vendor lock-in | $$$ | **MICROSOFT SHOPS** |
| **DigitalOcean** | ✅ Simple<br>✅ Cheap<br>✅ Good docs | ❌ Fewer services<br>❌ Less scalable | $ | **STARTUPS** ✅ |
| **Alibaba Cloud** | ✅ Cheap<br>✅ Good in Asia<br>✅ Hackathon sponsor | ❌ Less documentation<br>❌ English support | $$ | **DEMO/CHINA** |

**RECOMMENDATION (by stage):**
- **Development/FYP:** Local Docker + DigitalOcean ($50/month)
- **Hackathon Demo:** Alibaba Cloud (show sponsor integration)
- **Production/Enterprise:** AWS (most customers already use it)

**Estimated Monthly Costs:**

**DigitalOcean (Startup):**
```
- Droplet (4GB RAM, 2 vCPU): $24/month
- Managed PostgreSQL: $15/month
- Spaces (S3 alternative): $5/month
- Load Balancer: $10/month
- TOTAL: ~$54/month
```

**AWS (Production):**
```
- EC2 t3.medium x2: $60/month
- RDS PostgreSQL (db.t3.small): $40/month
- ElastiCache Redis: $20/month
- S3 + CloudFront: $20/month
- Load Balancer: $20/month
- TOTAL: ~$160/month
```

**AWS (Enterprise):**
```
- EKS Cluster: $144/month
- EC2 instances (auto-scaling): $300/month
- RDS Multi-AZ: $200/month
- ElastiCache: $50/month
- S3/CloudFront/WAF: $100/month
- TOTAL: ~$794/month + usage costs
```

---

## 🎯 RECOMMENDED FINAL STACK

### **Development/FYP Stack (Budget: $0-100/month)**
```
Backend:
  - FastAPI (Python 3.12)
  - PostgreSQL 17 (Docker or managed)
  - Redis (Docker or managed)
  - OpenAI GPT-4 (for quality)
  - SendGrid (100 emails/day free)
  - Twilio trial account

Frontend:
  - React 18 + TypeScript
  - Tailwind CSS
  - TanStack Query
  - Recharts

Deployment:
  - Docker Compose (local)
  - DigitalOcean ($50/month)
  - GitHub Actions (free CI/CD)

Monitoring:
  - Sentry (free tier)
  - Simple logging to files
```

### **Hackathon Demo Stack (Show Alibaba Integration)**
```
Backend:
  - FastAPI + PostgreSQL (same)
  - Alibaba Qwen for LLM ✅
  - Alibaba Qwen TTS for voice ✅
  - SendGrid for email
  - Twilio for WhatsApp

Frontend:
  - Same as above

Deployment:
  - Alibaba Cloud (free trial) ✅
  - Show multi-language (Urdu) ✅
  - Live demo with real WhatsApp ✅
```

### **Production/Enterprise Stack (Budget: $500-2000/month)**
```
Backend:
  - FastAPI + Uvicorn + Gunicorn
  - PostgreSQL 17 (AWS RDS Multi-AZ)
  - Redis (AWS ElastiCache)
  - OpenAI GPT-4 (primary) + Qwen (fallback)
  - ElevenLabs (voice synthesis)
  - SendGrid (Professional plan)
  - Twilio (production account)
  - Celery (background tasks)

Frontend:
  - React 18 + TypeScript
  - Tailwind CSS
  - TanStack Query
  - Recharts
  - Sentry (error tracking)

Infrastructure:
  - AWS EKS (Kubernetes)
  - AWS RDS (PostgreSQL)
  - AWS ElastiCache (Redis)
  - AWS S3 + CloudFront (static assets)
  - AWS ALB (load balancer)
  - AWS Route 53 (DNS)

Security:
  - AWS WAF (firewall)
  - AWS Shield (DDoS)
  - AWS Secrets Manager
  - SSL/TLS certificates

Monitoring:
  - Datadog (full-stack APM)
  - Sentry (errors)
  - CloudWatch (logs + metrics)

CI/CD:
  - GitHub Actions
  - Docker Hub
  - AWS ECR
```

---

## 📊 COST-BENEFIT ANALYSIS

### LLM Costs (Monthly Estimate)
**Scenario:** 50 campaigns/month, 10 targets/campaign, 5 messages/target = 2,500 messages

**OpenAI GPT-4:**
- Input: 2,500 messages × 500 tokens = 1.25M tokens
- Output: 2,500 responses × 200 tokens = 0.5M tokens
- Cost: (1.25M × $0.03) + (0.5M × $0.06) = $67.50/month

**Alibaba Qwen:**
- Same usage
- Cost: ~$22.50/month (estimated 3x cheaper)

**Savings with Qwen:** $45/month
**Quality tradeoff:** Medium (Qwen ~70% of GPT-4 quality)

**RECOMMENDATION:**
- Use OpenAI for complex conversations
- Use Qwen for simple follow-ups
- Offer customer choice

### Voice Synthesis Costs
**Scenario:** 100 voice calls/month, 30 seconds each = 50 minutes

**ElevenLabs:**
- 50 minutes × 60 seconds × 150 characters/second = 450K characters
- Cost: $30 per 1M characters = $13.50/month

**Azure TTS:**
- 450K characters = $7.20/month

**Qwen TTS:**
- ~$4.50/month (estimated)

**RECOMMENDATION:** ElevenLabs (quality matters for phishing realism)

---

## 🚀 IMPLEMENTATION SEQUENCE

### Phase 1: MVP (Weeks 1-4)
```
✅ PostgreSQL + FastAPI
✅ OpenAI GPT-4
✅ SendGrid (email)
✅ Docker Compose
✅ GitHub Actions
```

### Phase 2: Multi-Platform (Weeks 5-8)
```
✅ Add Twilio (WhatsApp + SMS)
✅ Add Redis (caching)
✅ Add Celery (background tasks)
✅ Add TanStack Query (frontend)
```

### Phase 3: Advanced Features (Weeks 9-12)
```
✅ Add ElevenLabs (voice)
✅ Add Sentry (monitoring)
✅ Add WebSockets (real-time)
✅ Add Kubernetes (scaling)
```

### Phase 4: Enterprise (Weeks 13-16)
```
✅ Add AWS deployment
✅ Add Datadog monitoring
✅ Add security hardening
✅ Add compliance features
```

---

## 💡 QUICK WINS TO ADD NOW

### 1. Add Environment Variables Management
```bash
pip install python-dotenv
```

```python
# backend/.env
DATABASE_URL=postgresql://user:pass@localhost/phishyou
OPENAI_API_KEY=sk-...
SENDGRID_API_KEY=SG....
TWILIO_ACCOUNT_SID=AC...
TWILIO_AUTH_TOKEN=...
SECRET_KEY=your-secret-key
```

```python
# backend/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str
    openai_api_key: str
    sendgrid_api_key: str
    twilio_account_sid: str
    twilio_auth_token: str
    secret_key: str
    
    class Config:
        env_file = ".env"

settings = Settings()
```

### 2. Add Request Validation
```python
# backend/schemas/common.py
from pydantic import BaseModel, validator, EmailStr

class EmailField(BaseModel):
    email: EmailStr
    
    @validator('email')
    def email_must_be_lowercase(cls, v):
        return v.lower()
```

### 3. Add Rate Limiting
```bash
pip install slowapi
```

```python
# backend/main.py
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/api/auth/login")
@limiter.limit("5/minute")
async def login(...):
    pass
```

### 4. Add Request Logging
```python
# backend/middleware/logging.py
import time
import logging

logger = logging.getLogger(__name__)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time
    
    logger.info(
        f"{request.method} {request.url.path} "
        f"status={response.status_code} duration={duration:.2f}s"
    )
    
    return response
```

---

## ✅ FINAL RECOMMENDATIONS SUMMARY

| Category | Development/FYP | Hackathon Demo | Production |
|----------|-----------------|----------------|------------|
| **LLM** | OpenAI GPT-4 | Alibaba Qwen ✅ | OpenAI + Qwen fallback |
| **Voice** | Azure TTS | Qwen TTS ✅ | ElevenLabs |
| **Email** | SendGrid free | SendGrid free | SendGrid Pro |
| **SMS/WhatsApp** | Twilio trial | Twilio trial | Twilio production |
| **Database** | PostgreSQL Docker | PostgreSQL Docker | AWS RDS |
| **Cache** | Redis Docker | Redis Docker | AWS ElastiCache |
| **Deployment** | Local/DigitalOcean | Alibaba Cloud ✅ | AWS EKS |
| **Monitoring** | Logs + Sentry | Logs + Sentry | Datadog |
| **Budget** | $0-100/month | $50/month | $500-2000/month |

---

**Use this guide to make informed technology choices at each stage of your project. Start simple, scale as needed.**

**Good luck! 🚀**
