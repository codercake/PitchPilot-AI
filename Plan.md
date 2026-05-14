# PitchPilot AI — Development Plan

> See the detailed 7-day sprint plan in the project artifacts.

## Quick Start

```bash
# 1. Clone and enter the project
cd pitchpilot-ai

# 2. Copy environment variables
cp .env.example .env

# 3. Start all services
docker compose up -d --build

# 4. Run database migrations
docker compose exec backend alembic upgrade head

# 5. Access the app
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

## Architecture

- **Frontend**: Next.js 15 (App Router) + TypeScript + Tailwind + ShadCN
- **Backend**: FastAPI + SQLAlchemy 2.0 (async) + Alembic
- **Database**: PostgreSQL 16
- **Cache**: Redis 7
- **Tasks**: Celery
- **AI**: OpenAI GPT-4o
- **Payments**: Razorpay
- **Deploy**: Docker Compose + Nginx
