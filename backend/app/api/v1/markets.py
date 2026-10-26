from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.market import Market
from app.models.user import User
from app.schemas.common import MarketCreateRequest, MarketResponse

router = APIRouter(prefix="/markets", tags=["markets"])


@router.get("/states", response_model=list[str])
def list_states(db: Session = Depends(get_db)) -> list[str]:
    rows = (
        db.query(Market.state)
        .filter(Market.is_active.is_(True), Market.state.isnot(None), Market.state != "")
        .distinct()
        .order_by(Market.state)
        .all()
    )
    return [row[0] for row in rows]


@router.get("/districts", response_model=list[str])
def list_districts(
    state: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
) -> list[str]:
    rows = (
        db.query(Market.district)
        .filter(
            Market.is_active.is_(True),
            Market.state == state,
            Market.district.isnot(None),
            Market.district != "",
        )
        .distinct()
        .order_by(Market.district)
        .all()
    )
    return [row[0] for row in rows]


@router.get("", response_model=list[MarketResponse])
def list_markets(
    is_active: bool | None = Query(default=True),
    state: str | None = Query(default=None),
    district: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[Market]:
    query = db.query(Market)
    if is_active is not None:
        query = query.filter(Market.is_active.is_(is_active))
    if state is not None:
        query = query.filter(Market.state == state)
    if district is not None:
        query = query.filter(Market.district == district)
    return query.order_by(Market.name).all()


@router.get("/{market_id}", response_model=MarketResponse)
def get_market(market_id: int, db: Session = Depends(get_db)) -> Market:
    market = db.get(Market, market_id)
    if market is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Market not found")
    return market


@router.post("", response_model=MarketResponse, status_code=status.HTTP_201_CREATED)
def create_market(
    payload: MarketCreateRequest,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Market:
    market = Market(**payload.model_dump())
    db.add(market)
    db.commit()
    db.refresh(market)
    return market
