from __future__ import annotations

import logging
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Any

import httpx

from app.clients.base import ExternalDataResponse, TTLCache, utc_now
from app.core.config import settings

logger = logging.getLogger(__name__)

# Official data.gov.in resource: Current Daily Price of Various Commodities from Various Markets (Mandi)
MANDI_RESOURCE_ID = "9ef84268-d588-465a-a308-a864a43d0070"
MANDI_API_URL = f"https://api.data.gov.in/resource/{MANDI_RESOURCE_ID}"


def _as_decimal(value: Any) -> Decimal | None:
    if value is None or value == "":
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return None


def _parse_date(value: Any) -> datetime | None:
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(str(value).strip(), fmt)
        except ValueError:
            continue
    return None


def normalize_mandi_record(raw: dict[str, Any]) -> dict[str, Any]:
    """Normalize data.gov.in mandi record to internal schema."""
    # Field names vary across datasets; map known variants
    state = raw.get("state") or raw.get("State") or raw.get("state_name") or ""
    district = raw.get("district") or raw.get("District") or raw.get("district_name") or ""
    market = raw.get("market") or raw.get("Market") or raw.get("market_name") or ""
    commodity = raw.get("commodity") or raw.get("Commodity") or ""
    variety = raw.get("variety") or raw.get("Variety") or ""
    grade = raw.get("grade") or raw.get("Grade") or ""

    arrival_date = (
        raw.get("arrival_date")
        or raw.get("Arrival_Date")
        or raw.get("Price Date")
        or raw.get("price_date")
    )

    # Arrivals may not be in this resource
    arrivals_raw = (
        raw.get("arrivals")
        or raw.get("Arrivals")
        or raw.get("arrivals_tonnes")
        or raw.get("Arrivals (Tonnes)")
    )

    return {
        "state": str(state).strip(),
        "district": str(district).strip(),
        "market": str(market).strip(),
        "commodity": str(commodity).strip(),
        "variety": str(variety).strip(),
        "grade": str(grade).strip(),
        "min_price": _as_decimal(raw.get("min_price") or raw.get("Min_Price") or raw.get("min_price_rs")),
        "max_price": _as_decimal(raw.get("max_price") or raw.get("Max_Price") or raw.get("max_price_rs")),
        "modal_price": _as_decimal(
            raw.get("modal_price") or raw.get("Modal_Price") or raw.get("modal_price_rs")
        ),
        "arrivals_tonnes": _as_decimal(arrivals_raw),
        "reported_date": arrival_date,
    }


class MandiClient:
    def __init__(self) -> None:
        self._cache = TTLCache(settings.MANDI_CACHE_TTL_SECONDS)

    async def fetch_prices(
        self,
        *,
        state: str | None = None,
        district: str | None = None,
        commodity: str | None = None,
        market: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> ExternalDataResponse[list[dict[str, Any]]]:
        cache_params = {
            "state": state,
            "district": district,
            "commodity": commodity,
            "market": market,
            "limit": limit,
            "offset": offset,
        }
        cached = self._cache.get("mandi_prices", cache_params)
        if cached:
            cached.status = "stale" if cached.status == "ok" else cached.status
            return cached

        if not settings.DATA_GOV_API_KEY:
            return ExternalDataResponse(
                source="data.gov.in",
                retrieved_at=utc_now(),
                data_timestamp=None,
                status="unavailable",
                error="DATA_GOV_API_KEY not configured",
            )

        params: dict[str, Any] = {
            "api-key": settings.DATA_GOV_API_KEY,
            "format": "json",
            "limit": min(max(limit, 1), 1000),
            "offset": max(offset, 0),
        }
        filters: dict[str, str] = {}
        if state:
            filters["state"] = state
        if district:
            filters["district"] = district
        if commodity:
            filters["commodity"] = commodity
        if market:
            filters["market"] = market
        for key, value in filters.items():
            params[f"filters[{key}]"] = value

        try:
            async with httpx.AsyncClient(timeout=settings.HTTP_TIMEOUT_SECONDS) as client:
                response = await client.get(MANDI_API_URL, params=params)
                response.raise_for_status()
                payload = response.json()
        except httpx.HTTPError as exc:
            logger.error("Mandi API error: %s", exc)
            return ExternalDataResponse(
                source="data.gov.in",
                retrieved_at=utc_now(),
                data_timestamp=None,
                status="error",
                error=str(exc),
            )

        records = payload.get("records", [])
        normalized = [normalize_mandi_record(r) for r in records]

        warnings: list[str] = []
        if not any(r.get("arrivals_tonnes") is not None for r in normalized):
            warnings.append(
                "Arrivals not available from live mandi endpoint; use historical demand_data path"
            )

        data_timestamp = None
        for rec in normalized:
            parsed = _parse_date(rec.get("reported_date"))
            if parsed and (data_timestamp is None or parsed > data_timestamp):
                data_timestamp = parsed

        result = ExternalDataResponse(
            source="data.gov.in",
            retrieved_at=utc_now(),
            data_timestamp=data_timestamp,
            status="ok",
            data=normalized,
            warnings=warnings,
        )
        self._cache.set("mandi_prices", cache_params, result)
        return result

    async def fetch_arrivals(
        self,
        **kwargs: Any,
    ) -> ExternalDataResponse[list[dict[str, Any]]]:
        """Fetch mandi data and filter to records with arrivals where available."""
        prices_response = await self.fetch_prices(**kwargs)
        if prices_response.status != "ok" or not prices_response.data:
            return ExternalDataResponse(
                source=prices_response.source,
                retrieved_at=prices_response.retrieved_at,
                data_timestamp=prices_response.data_timestamp,
                status=prices_response.status,
                error=prices_response.error,
                warnings=prices_response.warnings,
            )

        with_arrivals = [r for r in prices_response.data if r.get("arrivals_tonnes") is not None]
        warnings = list(prices_response.warnings)
        if not with_arrivals:
            warnings.append("No arrival data in current mandi API response")

        return ExternalDataResponse(
            source=prices_response.source,
            retrieved_at=prices_response.retrieved_at,
            data_timestamp=prices_response.data_timestamp,
            status="ok" if with_arrivals else "unavailable",
            data=with_arrivals,
            warnings=warnings,
        )
