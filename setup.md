# AgriPrice AI — Setup & Run

Simple steps to run the database, backend API, and frontend app locally.

## Prerequisites

- **Python 3.11+**
- **Node.js 18+** and npm
- **Docker** (for PostgreSQL)

## One-time setup

### 1. Environment files

From the project root:

```bash
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

Edit **`.env`** (root) — Postgres for Docker:

- `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`

Edit **`backend/.env`**:

- `DATABASE_URL` must match the same user, password, db, and host (`localhost:5432`), for example:
  `postgresql+psycopg2://agriprice:password@localhost:5432/agriprice`
- `JWT_SECRET_KEY` — any long random string for local dev
- Optional but recommended for live data:
  - `DATA_GOV_API_KEY` — mandi prices (data.gov.in)
  - `OPENWEATHER_API_KEY` — dashboard weather widget
  - `GOOGLE_MAPS_API_KEY` — driving routes (optional; haversine fallback if empty)

Edit **`frontend/.env`**:

- `VITE_API_BASE_URL=` — leave empty to use Vite proxy to the backend
- `VITE_INFERENCE_MODE=api` — live recommendations (`demo` uses mock data only)

### 2. Start PostgreSQL

```bash
docker compose up -d
```

Check: `docker ps` should show container `agri_price`.

### 3. Backend dependencies & database

```bash
cd backend
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python scripts/seed_masters.py
```

ML model files should already be under `backend/models/` (`.pkl` / `.h5`).

### 4. Frontend dependencies

```bash
cd frontend
npm install
```

## Run (every day)

Use **three terminals** (or run DB once and keep it up).

**Terminal 1 — database** (if not already running):

```bash
docker compose up -d
```

**Terminal 2 — backend:**

```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

**Terminal 3 — frontend:**

```bash
cd frontend
npm run dev
```

## URLs

| Service | URL |
|--------|-----|
| Web app | http://localhost:5173 |
| API | http://localhost:8000 |
| Swagger docs | http://localhost:8000/docs |
| Health | http://localhost:8000/health |
| Model health | http://localhost:8000/api/v1/health/models |

Log in or sign up via the app (`/signup`, `/login`). Open **Dashboard** for the weather widget and selling recommendation wizard.

## Quick checks

```bash
# Backend tests
cd backend && source venv/bin/activate && pytest tests/ -q

# Frontend typecheck
cd frontend && npm run typecheck
```

## Notes

- The Vite dev server proxies `/api` to `http://localhost:8000` — do not put API keys in the frontend.
- Price/arrivals ML needs **historical market data** in the DB; without enough history, predictions return `insufficient_history` (no fake features).
- For more detail: [README.md](./README.md), [docs/api.md](./docs/api.md).

## Where to get API keys

Set these in `backend/.env` (and optionally mirror names in the root `.env` for reference). **Never** commit real keys or put them in `frontend/.env`.

| Variable | Service | Where to register / get a key |
|----------|---------|-------------------------------|
| `DATA_GOV_API_KEY` | data.gov.in (Indian government open data) | Create an account and request an API key from the [Data.gov.in](https://data.gov.in/) portal. After login, use the developer/API section (often linked as **APIs** or **Register for API access**). Mandi prices use the OGD resource API documented at [api.data.gov.in](https://api.data.gov.in/). |
| `OPENWEATHER_API_KEY` | OpenWeather | Sign up at [OpenWeather](https://openweathermap.org/), then create a key under [API keys](https://home.openweathermap.org/api_keys). The free tier is enough for local dev and the dashboard weather widget. |
| `GOOGLE_MAPS_API_KEY` | Google Maps Platform (Routes) | Go to [Google Cloud Console](https://console.cloud.google.com/), create or select a project, enable billing if required, then open [Google Maps Platform](https://console.cloud.google.com/google/maps-apis) and enable **Routes API** (and related Maps APIs if you add a map UI later). Create credentials under [APIs & Services → Credentials](https://console.cloud.google.com/apis/credentials) → **Create credentials** → **API key**. Restrict the key to Routes API in production. Optional for local dev: routing falls back to distance estimates if this key is empty. |

**Quick links**

- Data.gov.in home: https://data.gov.in/
- Data.gov.in API docs: https://api.data.gov.in/
- OpenWeather: https://openweathermap.org/
- OpenWeather API keys: https://home.openweathermap.org/api_keys
- Google Cloud Console: https://console.cloud.google.com/
- Google Maps Platform: https://mapsplatform.google.com/
- Google API credentials: https://console.cloud.google.com/apis/credentials
