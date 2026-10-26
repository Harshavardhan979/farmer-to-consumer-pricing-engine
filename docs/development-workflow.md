# Development Workflow

This document describes the end-to-end development process for AGRIPrice AI, from initial setup through deployment.

## 1. Project Setup

- Clone the repository
- Copy `.env.example` files to `.env` (root, backend, frontend)
- Start PostgreSQL: `docker compose up -d`
- Set up backend virtual environment and install dependencies
- Install frontend dependencies with npm

See the root [README](../README.md) for exact commands.

## 2. API Selection

- Research and select agricultural market price data APIs
- Evaluate coverage for target regions and crops
- Document API endpoints, rate limits, and pricing
- Store API keys in `MARKET_API_KEY` environment variable

## 3. Weather API Selection

- Select a weather API with forecast support for farmer locations
- Evaluate granularity (hourly vs daily) and historical data availability
- Store API keys in `WEATHER_API_KEY` environment variable

## 4. Location / Nearby-Market Service

- Choose a geolocation or places API for identifying nearby markets
- Define search radius and market type filters
- Store API keys in `LOCATION_API_KEY` environment variable

## 5. Database Design

- Design schema for farmers, crops, produce batches, recommendations, and history
- Choose ORM (e.g. SQLAlchemy) and migration tool (e.g. Alembic)
- Implement models and migrations in `backend/app/models/` and `backend/app/database/`
- Connect via `DATABASE_URL`

## 6. Data Collection Services

- Implement backend services to fetch and cache market and weather data
- Schedule periodic updates where appropriate
- Store raw and processed data in PostgreSQL

## 7. Historical Dataset Collection

- In Google Colab, collect historical price, weather, and produce data
- Clean, validate, and document datasets
- Datasets remain in Colab or external storage — not in this repository

## 8. ML Work in Google Colab

All ML development happens in Colab:

1. Data collection and preprocessing
2. Feature engineering
3. Model training (price, demand, freshness, spoilage)
4. Model evaluation and comparison
5. Hyperparameter tuning

**No `ml/`, `data/`, `notebooks/`, or `training/` folders in this repository.**

## 9. Export Trained Models as `.pkl`

- Serialize final trained models using pickle or joblib in Colab
- Validate exported models load correctly
- Document required input features and output format

## 10. Copy `.pkl` Files into Backend

- Place inference-ready models in `backend/models/`, for example:
  - `price_model.pkl`
  - `demand_model.pkl`
  - `freshness_model.pkl`
  - `spoilage_model.pkl`
- Do not commit fake or placeholder model files during setup

## 11. FastAPI Inference

- Implement inference services in `backend/app/services/`
- Load `.pkl` models at startup or on first request
- Expose prediction endpoints via `backend/app/api/`
- Keep inference isolated from training logic

## 12. Optimization Engine

- Implement optimization logic in `backend/app/services/`
- Inputs: ML predictions + market/weather data + farmer constraints
- Outputs: recommended price, selling time, market, expected revenue/profit
- **ML models predict; the optimization engine decides**
- Do not treat the optimizer as another ML model unless technically justified

## 13. Frontend

- Build farmer-facing flows in `frontend/src/`
- Use shadcn/ui components consistently
- Connect to backend API via `VITE_API_BASE_URL`
- Add Recharts visualizations when dashboard features are needed

## 14. Testing

- Backend tests in `tests/backend/`
- Frontend tests in `tests/frontend/`
- Integration tests for API endpoints and inference pipelines
- Run tests in CI before deployment

## 15. Deployment

- Containerize backend (and optionally frontend) for production
- Configure production `DATABASE_URL` and API keys via secrets management
- Set CORS origins for production frontend URL
- Deploy PostgreSQL (managed service or container)
- Monitor health endpoints and model inference latency

## Local Development Quick Reference

```bash
# PostgreSQL
docker compose up -d

# Backend
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Frontend
cd frontend
npm run dev
```

## What Not to Do in This Repository

- Do not add ML training code or notebooks
- Do not hardcode API keys or secrets
- Do not create fake `.pkl` model files
- Do not implement features ahead of the planned phase (auth, APIs, optimization) without explicit instruction
