from fastapi import APIRouter, Query

from app.clients.mandi_client import MandiClient

router = APIRouter(prefix="/mandi", tags=["mandi"])
_mandi_client = MandiClient()


@router.get("/prices")
async def get_mandi_prices(
    state: str | None = Query(default=None),
    district: str | None = Query(default=None),
    commodity: str | None = Query(default=None),
    market: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
) -> dict:
    response = await _mandi_client.fetch_prices(
        state=state,
        district=district,
        commodity=commodity,
        market=market,
        limit=limit,
        offset=offset,
    )
    return response.to_dict()


@router.get("/arrivals")
async def get_mandi_arrivals(
    state: str | None = Query(default=None),
    commodity: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=1000),
) -> dict:
    response = await _mandi_client.fetch_arrivals(
        state=state,
        commodity=commodity,
        limit=limit,
    )
    return response.to_dict()
