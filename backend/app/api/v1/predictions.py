from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_farmer, get_current_farmer_optional
from app.db.session import get_db
from app.models.crop import Crop
from app.models.farmer import Farmer
from app.models.market import Market
from app.models.prediction import Prediction
from app.models.produce_batch import ProduceBatch
from app.schemas.common import PredictionResponse, PricePredictionRequest, PricePredictionResponse
from app.services.inference import run_price_prediction

router = APIRouter(prefix="/predictions", tags=["predictions"])


@router.get("", response_model=list[PredictionResponse])
def list_predictions(
    produce_batch_id: int | None = Query(default=None),
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
) -> list[Prediction]:
    query = (
        db.query(Prediction)
        .join(ProduceBatch, Prediction.produce_batch_id == ProduceBatch.id)
        .filter(ProduceBatch.farmer_id == farmer.id)
    )
    if produce_batch_id is not None:
        query = query.filter(Prediction.produce_batch_id == produce_batch_id)
    return query.order_by(Prediction.predicted_at.desc()).all()


@router.post("/price", response_model=PricePredictionResponse, status_code=status.HTTP_201_CREATED)
def predict_price(
    payload: PricePredictionRequest,
    _: Farmer | None = Depends(get_current_farmer_optional),
    db: Session = Depends(get_db),
) -> PricePredictionResponse:

    crop = db.get(Crop, payload.crop_id)
    if crop is None or not crop.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or inactive crop")

    market = db.get(Market, payload.market_id)
    if market is None or not market.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or inactive market")

    result = run_price_prediction(
        db,
        crop=crop,
        market=market,
        variety=payload.variety,
        grade=payload.grade,
        prediction_date=payload.prediction_date,
    )
    db.commit()
    db.refresh(result.prediction)

    return PricePredictionResponse(
        crop_id=crop.id,
        commodity=crop.name,
        market_id=market.id,
        market=market.name,
        district=market.district,
        state=market.state,
        predicted_price=result.predicted_price_kg,
        unit="kg",
        prediction_horizon="next_day",
        confidence=result.prediction.confidence,
        prediction_id=result.prediction.id,
        model_version=result.model_version,
        warnings=result.warnings,
    )
