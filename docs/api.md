# API Reference

Base URL: `http://localhost:8000`

Interactive docs: `/docs`

## Health

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Application health |
| GET | `/api/v1/health/models` | ML model load status |

## Weather

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/weather/current?latitude=&longitude=` | Live OpenWeather data |

## Mandi Data

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/mandi/prices` | Live mandi prices from data.gov.in |
| GET | `/api/v1/mandi/arrivals` | Arrivals where available |

## Predictions

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/predict/price` | Price prediction (Model 1) |
| POST | `/api/v1/predict/arrivals` | Arrivals prediction (Model 2) |
| POST | `/api/v1/predict/freshness` | Freshness from image (Model 3) |
| POST | `/api/v1/predict/spoilage` | Spoilage risk (Model 4) |

## Recommendation

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/recommend` | Full market × time optimization |

### Recommend Request

```json
{
  "crop": "Tomato",
  "variety": "Local",
  "quantity_kg": 500,
  "harvest_datetime": "2025-09-11T10:00:00Z",
  "latitude": 12.9716,
  "longitude": 77.5946,
  "minimum_price_inr_per_kg": 20,
  "storage_available": false,
  "transport_available": true
}
```
