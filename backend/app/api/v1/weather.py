from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.weather_data import WeatherData
from app.models.user import User
from app.schemas.common import WeatherDataCreateRequest, WeatherDataResponse
from app.services.weather_service import get_current_weather

router = APIRouter(prefix="/weather", tags=["weather"])


@router.get("/current")
async def current_weather(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
) -> dict:
    """Live weather from OpenWeather for farmer coordinates."""
    response = await get_current_weather(latitude, longitude)
    return response.to_dict()


@router.get("", response_model=list[WeatherDataResponse])
def list_weather_data(
    market_id: int | None = Query(default=None),
    from_time: datetime | None = Query(default=None),
    to_time: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[WeatherData]:
    query = db.query(WeatherData)
    if market_id is not None:
        query = query.filter(WeatherData.market_id == market_id)
    if from_time is not None:
        query = query.filter(WeatherData.recorded_at >= from_time)
    if to_time is not None:
        query = query.filter(WeatherData.recorded_at <= to_time)
    return query.order_by(WeatherData.recorded_at.desc()).all()


@router.post("", response_model=WeatherDataResponse, status_code=201)
def create_weather_data(
    payload: WeatherDataCreateRequest,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WeatherData:
    record = WeatherData(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record
