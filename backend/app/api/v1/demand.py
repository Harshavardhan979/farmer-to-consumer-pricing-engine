from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.demand_data import DemandData
from app.models.user import User
from app.schemas.common import DemandDataCreateRequest, DemandDataResponse

router = APIRouter(prefix="/demand", tags=["demand"])


@router.get("", response_model=list[DemandDataResponse])
def list_demand_data(
    crop_id: int | None = Query(default=None),
    market_id: int | None = Query(default=None),
    from_time: datetime | None = Query(default=None),
    to_time: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[DemandData]:
    query = db.query(DemandData)
    if crop_id is not None:
        query = query.filter(DemandData.crop_id == crop_id)
    if market_id is not None:
        query = query.filter(DemandData.market_id == market_id)
    if from_time is not None:
        query = query.filter(DemandData.recorded_at >= from_time)
    if to_time is not None:
        query = query.filter(DemandData.recorded_at <= to_time)
    return query.order_by(DemandData.recorded_at.desc()).all()


@router.post("", response_model=DemandDataResponse, status_code=201)
def create_demand_data(
    payload: DemandDataCreateRequest,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DemandData:
    record = DemandData(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record
