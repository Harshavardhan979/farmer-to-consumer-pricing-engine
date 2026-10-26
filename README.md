# AGRIPrice AI

**Farmer-to-Consumer Dynamic Pricing Engine for Perishable Agricultural Products**

AGRIPrice AI is an AI-powered dynamic pricing and selling-time recommendation system for farmers selling perishable agricultural products. It helps farmers decide when, where, and at what price to sell produce to maximize revenue and reduce spoilage.

## The Problem

Perishable crops lose value quickly. Farmers face unpredictable prices, weather-driven demand shifts, and spoilage risk — often selling too early, too late, or at suboptimal prices.

## The Goal

Combine market data, weather data, farmer-provided crop information, and ML predictions to recommend:

- Optimal selling price
- Best selling time
- Best market to sell in
- Expected revenue and profit
- Confidence and explanations

**Core principle:** ML models **predict**. The optimization engine **decides**.

## High-Level Architecture

```
Farmer → React Frontend → FastAPI Backend → PostgreSQL
                              ↓
                    Market / Weather / Location APIs
                              ↓
                    .pkl models (inference)
                              ↓
                    Optimization Engine → Recommendations
```

ML training happens in **Google Colab**. Trained models are exported as `.pkl` files and copied into `backend/models/` for FastAPI inference.

See [docs/architecture.md](./docs/architecture.md) for full details.

## Technology Stack

| Layer | Stack |
|-------|-------|
| Frontend | React, Vite, TypeScript, shadcn/ui, Tailwind CSS |
| Backend | Python, FastAPI, Uvicorn, Pydantic |
| Database | PostgreSQL 16 (Docker Compose) |
| ML Training | Google Colab |
| ML Inference | FastAPI + `.pkl` files |

See [docs/technology-stack.md](./docs/technology-stack.md) for details.

## Project Structure

```
agri-price-ai/
├── backend/           # FastAPI application
├── frontend/          # React + Vite + shadcn/ui
├── docs/              # Documentation
├── tests/             # Test suites (future)
├── docker-compose.yml # PostgreSQL 16
└── README.md
```

## Getting Started

### Prerequisites

- Node.js and npm
- Python 3.11+
- Docker and Docker Compose
- PostgreSQL 16 image available locally (`postgres:16`)

### 1. Environment

```bash
cp .env.example .env
# Edit .env and set POSTGRES_PASSWORD

cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

### 2. PostgreSQL

```bash
docker compose up -d
```

Verify: `docker ps` should show `erp_postgres` running.

### 3. Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

### 4. Frontend

```bash
cd frontend
npm install
npm run dev
```

- App: http://localhost:5173

## Development Workflow

See [docs/development-workflow.md](./docs/development-workflow.md) for the full 15-step process from setup through deployment.

## Documentation

- [Project Overview](./docs/project-overview.md)
- [Architecture](./docs/architecture.md)
- [Technology Stack](./docs/technology-stack.md)
- [Development Workflow](./docs/development-workflow.md)
- [Model Contracts](./docs/models.md)
- [API Reference](./docs/api.md)
- [Data Sources](./docs/data-sources.md)
- [Optimization](./docs/optimization.md)

## Environment Variables

| Variable | Description |
|----------|-------------|
| `DATA_GOV_API_KEY` | data.gov.in mandi API key |
| `OPENWEATHER_API_KEY` | OpenWeather current weather |
| `GOOGLE_MAPS_API_KEY` | Google Routes (optional; haversine fallback) |
| `FRESHNESS_PREPROCESSING_MODE` | `divide_255` (provisional) |

## Testing

```bash
cd backend && source venv/bin/activate && pytest tests/ -v
```

## Current Status

MVP implemented: ML inference services (price, arrivals, freshness, spoilage), external clients (mandi, weather, routing), optimization engine, `POST /api/v1/recommend`, dashboard weather widget, and 8-step farmer wizard. Set `VITE_INFERENCE_MODE=api` for live recommendations.

## License

TBD

# backend

python scripts/seed_masters.py
