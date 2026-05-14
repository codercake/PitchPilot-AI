# 🚀 PitchPilot AI

**AI-powered SaaS platform for freelancers and agencies** to generate proposals, craft business emails, manage invoices, track payments, and analyze business metrics.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12-blue.svg)](https://python.org)
[![Next.js](https://img.shields.io/badge/Next.js-15-black.svg)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com)

---

## ✨ Features

- **AI Proposal Generator** — Generate professional proposals with scope, deliverables, and pricing
- **AI Email Generator** — Create follow-ups, payment reminders, cold outreach, and upsell emails
- **Invoice System** — Create, track, and manage invoices with PDF export and payment links
- **Subscription Billing** — Free, Pro, and Team plans with Razorpay integration
- **Analytics Dashboard** — Revenue charts, invoice tracking, AI usage metrics, and KPIs

## 🏗 Architecture

```
pitchpilot-ai/
├── frontend/            # Next.js 15 App Router
│   ├── src/
│   │   ├── app/         # App Router pages
│   │   ├── components/  # Reusable UI components
│   │   ├── lib/         # Utilities, API client, hooks
│   │   └── stores/      # Zustand stores
│   └── ...
├── backend/             # FastAPI application
│   ├── app/
│   │   ├── api/         # Route handlers (versioned)
│   │   ├── core/        # Config, security, dependencies
│   │   ├── models/      # SQLAlchemy models
│   │   ├── schemas/     # Pydantic schemas
│   │   ├── services/    # Business logic
│   │   └── tasks/       # Celery background tasks
│   ├── alembic/         # Database migrations
│   └── ...
├── docker/              # Docker configurations
└── docker-compose.yml   # Full stack orchestration
```

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ (for local frontend dev)
- Python 3.12+ (for local backend dev)

### Using Docker (Recommended)

```bash
# 1. Clone the repository
git clone https://github.com/your-org/pitchpilot-ai.git
cd pitchpilot-ai

# 2. Set up environment variables
cp .env.example .env
# Edit .env with your actual API keys

# 3. Start all services
docker compose up -d --build

# 4. Run database migrations
docker compose exec backend alembic upgrade head

# 5. Open the app
open http://localhost:3000
```

### Local Development

**Backend:**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## 🔑 Environment Variables

See [`.env.example`](.env.example) for all required variables.

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection string |
| `REDIS_URL` | Redis connection string |
| `JWT_SECRET_KEY` | Secret for JWT token signing |
| `OPENAI_API_KEY` | OpenAI API key for AI features |
| `RAZORPAY_KEY_ID` | Razorpay API key |
| `RAZORPAY_KEY_SECRET` | Razorpay API secret |

## 📚 API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Testing

```bash
# Backend tests
cd backend && pytest

# Frontend tests
cd frontend && npm test
```

## 📦 Deployment

See the [Production Deployment Guide](docs/deployment.md) for detailed instructions.

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
