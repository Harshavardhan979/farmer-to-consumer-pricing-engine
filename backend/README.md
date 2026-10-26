# AGRIPrice AI Backend

FastAPI backend for the AGRIPrice AI dynamic pricing engine.

## Setup

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Ensure PostgreSQL is running via Docker Compose from the project root:

```bash
cd ..
docker compose up -d postgres
```

## Database

Run migrations and seed master data:

```bash
cd backend
source .venv/bin/activate
alembic upgrade head
python scripts/seed_masters.py
```

## Run

```bash
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

## Architecture

- **ML inference only**: Colab-exported `.pkl` files are loaded from `backend/models/` when present.
- **Optimization engine**: Rule-based scoring/search in `app/services/optimizer.py` (not ML).
- **Predictions vs recommendations**: ML outputs are stored in `predictions`; optimizer decisions in `recommendations` and `recommendation_options`.

## Key endpoints

- `POST /api/v1/auth/signup` — name + mobile + password
- `POST /api/v1/auth/login` — mobile + password → JWT
- `GET /api/v1/crops`, `GET /api/v1/markets` — master data
- `POST /api/v1/produce-batches` — farmer inventory
- `POST /api/v1/produce-batches/{id}/recommend` — inference + optimization
- `GET /api/v1/recommendations/{id}` — recommendation with candidate options
- `POST /api/v1/transactions` — record actual sales

## ML Models

Trained models (`.pkl` files) exported from Google Colab are placed in `backend/models/` for inference. Training is not done in this repository. No fake model files are included.
