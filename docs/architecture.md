# Architecture

## High-Level System Flow

```mermaid
flowchart TB
    Farmer[Farmer]
    Frontend[React_Frontend]
    Backend[FastAPI_Backend]
    DB[(PostgreSQL)]
    MarketAPI[Market_API]
    WeatherAPI[Weather_API]
    LocationAPI[Location_API]
    PklModels[.pkl_Model_Files]
    Optimizer[Optimization_Engine]

    Farmer --> Frontend
    Frontend --> Backend
    Backend --> DB
    Backend --> MarketAPI
    Backend --> WeatherAPI
    Backend --> LocationAPI
    Backend --> PklModels
    PklModels --> Backend
    Backend --> Optimizer
    Optimizer --> Frontend
```

## Layer Responsibilities

### React Frontend

- Farmer-facing UI for entering crop and produce details
- Displays pricing recommendations, selling-time suggestions, and market options
- Visualizes trends and confidence indicators (charts via Recharts when needed)
- Communicates with the FastAPI backend over HTTP

### FastAPI Backend

- REST API for the frontend
- Orchestrates external data (market, weather, location)
- Loads trained `.pkl` models for inference
- Runs the optimization engine
- Persists application data in PostgreSQL

### PostgreSQL

- Stores farmer profiles, crop records, recommendations history, and configuration
- Schema will be designed in a later phase

### External Services (Future)

| Service | Purpose |
|---------|---------|
| Market API | Historical and current agricultural market prices |
| Weather API | Forecasts affecting supply, demand, and spoilage |
| Location / Nearby Market | Identifies relevant markets for the farmer |

## ML Architecture

ML training and experimentation happen **outside** this repository in **Google Colab**.

```mermaid
flowchart LR
    Colab[Google_Colab]
    Train[Training_and_Evaluation]
    Export[Export_.pkl]
    BackendModels[backend/models/]
    Inference[FastAPI_Inference]

    Colab --> Train --> Export --> BackendModels --> Inference
```

**Workflow:**

1. Data collection and preprocessing in Colab
2. Feature engineering and model training in Colab
3. Model evaluation in Colab
4. Export trained model as `.pkl`
5. Copy `.pkl` into `backend/models/`
6. FastAPI loads models and performs inference at request time

**Important:** No ML training code, notebooks, or datasets live in this repository.

## Prediction vs Optimization

```mermaid
flowchart TB
    Inputs[Market_Weather_Crop_Data]
    PriceModel[Price_Prediction_Model]
    DemandModel[Demand_Prediction_Model]
    FreshnessModel[Freshness_Model]
    SpoilageModel[Spoilage_Risk_Model]
    Optimizer[Dynamic_Pricing_Optimization]
    Output[Price_SellingTime_Market_Recommendation]

    Inputs --> PriceModel
    Inputs --> DemandModel
    Inputs --> FreshnessModel
    Inputs --> SpoilageModel
    PriceModel --> Optimizer
    DemandModel --> Optimizer
    FreshnessModel --> Optimizer
    SpoilageModel --> Optimizer
    Optimizer --> Output
```

- **ML models** output predictions (price, demand, freshness, spoilage risk)
- **Optimization engine** combines predictions with business rules and constraints to produce actionable recommendations

The optimization engine is **not** treated as another ML model unless a clear technical reason emerges later.

## Repository Layout (Foundation)

```
agri-price-ai/
├── frontend/          # React + Vite + shadcn/ui
├── backend/
│   ├── app/           # FastAPI application code
│   └── models/        # Exported .pkl inference files (future)
├── docs/              # Project documentation
├── tests/             # Test suites (future)
└── docker-compose.yml # PostgreSQL 16
```

## Security (Future)

- API keys stored in environment variables, never in source code
- Authentication and authorization to be added in a later phase
- CORS configured for local development; production origins to be set at deployment
