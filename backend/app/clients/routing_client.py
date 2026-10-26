from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

import httpx

from app.clients.base import ExternalDataResponse, TTLCache, utc_now
from app.core.config import settings

logger = logging.getLogger(__name__)


@dataclass
class RouteResult:
    distance_km: float
    travel_time_minutes: float
    origin_lat: float
    origin_lon: float
    dest_lat: float
    dest_lon: float


class RoutingProvider(ABC):
    @abstractmethod
    async def get_route(
        self,
        origin_lat: float,
        origin_lon: float,
        dest_lat: float,
        dest_lon: float,
    ) -> ExternalDataResponse[RouteResult]:
        ...

    @abstractmethod
    async def get_route_matrix(
        self,
        origin_lat: float,
        origin_lon: float,
        destinations: list[tuple[float, float]],
    ) -> ExternalDataResponse[list[RouteResult | None]]:
        ...


class GoogleRoutesProvider(RoutingProvider):
    ROUTES_URL = "https://routes.googleapis.com/directions/v2:computeRoutes"

    def __init__(self) -> None:
        self._cache = TTLCache(settings.ROUTE_CACHE_TTL_SECONDS)

    async def get_route(
        self,
        origin_lat: float,
        origin_lon: float,
        dest_lat: float,
        dest_lon: float,
    ) -> ExternalDataResponse[RouteResult]:
        matrix = await self.get_route_matrix(origin_lat, origin_lon, [(dest_lat, dest_lon)])
        if matrix.status != "ok" or not matrix.data:
            return ExternalDataResponse(
                source="google_routes",
                retrieved_at=matrix.retrieved_at,
                data_timestamp=None,
                status=matrix.status,
                error=matrix.error,
            )
        route = matrix.data[0]
        if route is None:
            return ExternalDataResponse(
                source="google_routes",
                retrieved_at=matrix.retrieved_at,
                data_timestamp=None,
                status="error",
                error="No route found",
            )
        return ExternalDataResponse(
            source="google_routes",
            retrieved_at=matrix.retrieved_at,
            data_timestamp=None,
            status="ok",
            data=route,
        )

    async def get_route_matrix(
        self,
        origin_lat: float,
        origin_lon: float,
        destinations: list[tuple[float, float]],
    ) -> ExternalDataResponse[list[RouteResult | None]]:
        if not settings.GOOGLE_MAPS_API_KEY:
            return self._haversine_fallback(origin_lat, origin_lon, destinations)

        cache_params = {
            "origin": (round(origin_lat, 4), round(origin_lon, 4)),
            "dests": [(round(d[0], 4), round(d[1], 4)) for d in destinations],
        }
        cached = self._cache.get("routes", cache_params)
        if cached:
            cached.status = "stale"
            return cached

        results: list[RouteResult | None] = []
        try:
            async with httpx.AsyncClient(timeout=settings.HTTP_TIMEOUT_SECONDS) as client:
                for dest_lat, dest_lon in destinations:
                    body = {
                        "origin": {
                            "location": {"latLng": {"latitude": origin_lat, "longitude": origin_lon}}
                        },
                        "destination": {
                            "location": {"latLng": {"latitude": dest_lat, "longitude": dest_lon}}
                        },
                        "travelMode": "DRIVE",
                        "routingPreference": "TRAFFIC_AWARE",
                    }
                    headers = {
                        "Content-Type": "application/json",
                        "X-Goog-Api-Key": settings.GOOGLE_MAPS_API_KEY,
                        "X-Goog-FieldMask": "routes.distanceMeters,routes.duration",
                    }
                    resp = await client.post(self.ROUTES_URL, json=body, headers=headers)
                    if resp.status_code != 200:
                        results.append(None)
                        continue
                    payload = resp.json()
                    routes = payload.get("routes", [])
                    if not routes:
                        results.append(None)
                        continue
                    route = routes[0]
                    distance_km = route.get("distanceMeters", 0) / 1000.0
                    duration_str = route.get("duration", "0s")
                    minutes = _parse_duration_minutes(duration_str)
                    results.append(
                        RouteResult(
                            distance_km=round(distance_km, 2),
                            travel_time_minutes=round(minutes, 1),
                            origin_lat=origin_lat,
                            origin_lon=origin_lon,
                            dest_lat=dest_lat,
                            dest_lon=dest_lon,
                        )
                    )
        except httpx.HTTPError as exc:
            logger.error("Google Routes API error: %s", exc)
            return self._haversine_fallback(origin_lat, origin_lon, destinations, error=str(exc))

        response = ExternalDataResponse(
            source="google_routes",
            retrieved_at=utc_now(),
            data_timestamp=None,
            status="ok",
            data=results,
        )
        self._cache.set("routes", cache_params, response)
        return response

    def _haversine_fallback(
        self,
        origin_lat: float,
        origin_lon: float,
        destinations: list[tuple[float, float]],
        error: str | None = None,
    ) -> ExternalDataResponse[list[RouteResult | None]]:
        """Estimate distance using haversine when Google Routes unavailable."""
        import math

        warnings = ["Using haversine distance estimate; travel time approximate"]
        if error:
            warnings.append(f"Google Routes failed: {error}")
        elif not settings.GOOGLE_MAPS_API_KEY:
            warnings.append("GOOGLE_MAPS_API_KEY not configured")

        results: list[RouteResult | None] = []
        for dest_lat, dest_lon in destinations:
            distance_km = _haversine_km(origin_lat, origin_lon, dest_lat, dest_lon)
            # Assume average road speed 40 km/h
            travel_minutes = (distance_km / 40.0) * 60.0
            results.append(
                RouteResult(
                    distance_km=round(distance_km, 2),
                    travel_time_minutes=round(travel_minutes, 1),
                    origin_lat=origin_lat,
                    origin_lon=origin_lon,
                    dest_lat=dest_lat,
                    dest_lon=dest_lon,
                )
            )

        return ExternalDataResponse(
            source="haversine_estimate",
            retrieved_at=utc_now(),
            data_timestamp=None,
            status="ok",
            data=results,
            warnings=warnings,
        )


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    import math

    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return r * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _parse_duration_minutes(duration: str) -> float:
    if duration.endswith("s"):
        return float(duration[:-1]) / 60.0
    return 0.0


def get_routing_provider() -> RoutingProvider:
    return GoogleRoutesProvider()
