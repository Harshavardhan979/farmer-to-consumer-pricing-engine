# External Data Sources

## Mandi Prices — data.gov.in

- **Resource ID:** `9ef84268-d588-465a-a308-a864a43d0070`
- **Endpoint:** `https://api.data.gov.in/resource/{resource_id}`
- **Env var:** `DATA_GOV_API_KEY`
- **Fields:** state, district, market, commodity, variety, min_price, max_price, modal_price, arrival_date
- **Note:** Arrivals may not be available from live endpoint; historical path uses `demand_data` table

## Weather — OpenWeather

- **Endpoint:** `https://api.openweathermap.org/data/2.5/weather`
- **Env var:** `OPENWEATHER_API_KEY`
- **Provides:** temperature, humidity, wind, cloud cover, forecast high/low
- **Does NOT provide:** Light, CO2 (required by spoilage model)

## Routing — Google Routes API

- **Endpoint:** `https://routes.googleapis.com/directions/v2:computeRoutes`
- **Env var:** `GOOGLE_MAPS_API_KEY`
- **Fallback:** Haversine distance estimate when key not configured

## Caching

All external responses cached with configurable TTLs:

- `MANDI_CACHE_TTL_SECONDS` (default 3600)
- `WEATHER_CACHE_TTL_SECONDS` (default 600)
- `ROUTE_CACHE_TTL_SECONDS` (default 1800)
