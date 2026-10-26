from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.crop import Crop
from app.models.market import Market
from app.models.market_price import MarketPrice
from app.models.user import User
from app.schemas.common import MarketPriceCreateRequest, MarketPriceResponse
from app.services.units import price_to_kg

router = APIRouter(prefix="/market-prices", tags=["market-prices"])


def _to_response(record: MarketPrice) -> MarketPriceResponse:
    return MarketPriceResponse(
        id=record.id,
        crop_id=record.crop_id,
        market_id=record.market_id,
        recorded_at=record.recorded_at,
        min_price=record.min_price,
        max_price=record.max_price,
        modal_price=record.modal_price,
        market_arrivals=record.market_arrivals,
        trading_volume=record.trading_volume,
        variety=record.variety,
        grade=record.grade,
        price_unit=record.price_unit,
        source=record.source,
        created_at=record.created_at,
        min_price_per_kg=price_to_kg(record.min_price, record.price_unit) if record.min_price else None,
        max_price_per_kg=price_to_kg(record.max_price, record.price_unit) if record.max_price else None,
        modal_price_per_kg=price_to_kg(record.modal_price, record.price_unit) if record.modal_price else None,
    )


@router.get("", response_model=list[MarketPriceResponse])
def list_market_prices(
    crop_id: int | None = Query(default=None),
    market_id: int | None = Query(default=None),
    from_time: datetime | None = Query(default=None),
    to_time: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[MarketPriceResponse]:
    query = db.query(MarketPrice)
    if crop_id is not None:
        query = query.filter(MarketPrice.crop_id == crop_id)
    if market_id is not None:
        query = query.filter(MarketPrice.market_id == market_id)
    if from_time is not None:
        query = query.filter(MarketPrice.recorded_at >= from_time)
    if to_time is not None:
        query = query.filter(MarketPrice.recorded_at <= to_time)
    records = query.order_by(MarketPrice.recorded_at.desc()).all()
    return [_to_response(record) for record in records]


@router.post("", response_model=MarketPriceResponse, status_code=status.HTTP_201_CREATED)
def create_market_price(
    payload: MarketPriceCreateRequest,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MarketPriceResponse:
    crop = db.get(Crop, payload.crop_id)
    if crop is None or not crop.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or inactive crop")

    market = db.get(Market, payload.market_id)
    if market is None or not market.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or inactive market")

    record = MarketPrice(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return _to_response(record)
