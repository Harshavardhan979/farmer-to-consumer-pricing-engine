from __future__ import annotations

from app.clients.weather_client import WeatherClient
from app.clients.base import ExternalDataResponse

_weather_client = WeatherClient()


async def get_current_weather(latitude: float, longitude: float) -> ExternalDataResponse[dict]:
    return await _weather_client.get_current_weather(latitude, longitude)
