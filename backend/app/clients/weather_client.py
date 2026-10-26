from __future__ import annotations

import logging
from typing import Any

import httpx

from app.clients.base import ExternalDataResponse, TTLCache, utc_now
from app.core.config import settings

logger = logging.getLogger(__name__)

OPENWEATHER_CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
OPENWEATHER_FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"


def _condition_text(weather_list: list[dict[str, Any]]) -> str:
    if not weather_list:
        return "Unknown"
    main = weather_list[0].get("main", "")
    desc = weather_list[0].get("description", "")
    return desc.title() if desc else main


class WeatherClient:
    def __init__(self) -> None:
        self._cache = TTLCache(settings.WEATHER_CACHE_TTL_SECONDS)

    async def get_current_weather(
        self, latitude: float, longitude: float
    ) -> ExternalDataResponse[dict[str, Any]]:
        cache_params = {"lat": round(latitude, 4), "lon": round(longitude, 4), "type": "current"}
        cached = self._cache.get("weather", cache_params)
        if cached:
            cached.status = "stale"
            return cached

        if not settings.OPENWEATHER_API_KEY:
            return ExternalDataResponse(
                source="openweathermap",
                retrieved_at=utc_now(),
                data_timestamp=None,
                status="unavailable",
                error="OPENWEATHER_API_KEY not configured",
            )

        params = {
            "lat": latitude,
            "lon": longitude,
            "appid": settings.OPENWEATHER_API_KEY,
            "units": "metric",
        }

        try:
            async with httpx.AsyncClient(timeout=settings.HTTP_TIMEOUT_SECONDS) as client:
                current_resp = await client.get(OPENWEATHER_CURRENT_URL, params=params)
                current_resp.raise_for_status()
                current = current_resp.json()

                forecast_resp = await client.get(OPENWEATHER_FORECAST_URL, params=params)
                forecast_resp.raise_for_status()
                forecast = forecast_resp.json()
        except httpx.HTTPError as exc:
            logger.error("OpenWeather API error: %s", exc)
            return ExternalDataResponse(
                source="openweathermap",
                retrieved_at=utc_now(),
                data_timestamp=None,
                status="error",
                error=str(exc),
            )

        # Compute daily high/low from next 8 forecast entries (~24h)
        temps = [item["main"]["temp"] for item in forecast.get("list", [])[:8]]
        high_c = max(temps) if temps else current["main"]["temp"]
        low_c = min(temps) if temps else current["main"]["temp"]

        rainfall_mm = 0.0
        if "rain" in current:
            rainfall_mm = float(current["rain"].get("1h", current["rain"].get("3h", 0)))

        location_name = current.get("name", "Your location")

        data = {
            "location_name": location_name,
            "latitude": latitude,
            "longitude": longitude,
            "temperature_c": round(current["main"]["temp"], 1),
            "feels_like_c": round(current["main"]["feels_like"], 1),
            "humidity_pct": current["main"]["humidity"],
            "wind_speed_mps": current["wind"].get("speed", 0),
            "cloud_cover_pct": current["clouds"].get("all", 0),
            "condition": _condition_text(current.get("weather", [])),
            "condition_main": current.get("weather", [{}])[0].get("main", ""),
            "high_c": round(high_c, 1),
            "low_c": round(low_c, 1),
            "rainfall_mm": rainfall_mm,
        }

        result = ExternalDataResponse(
            source="openweathermap",
            retrieved_at=utc_now(),
            data_timestamp=utc_now(),
            status="ok",
            data=data,
        )
        self._cache.set("weather", cache_params, result)
        return result
