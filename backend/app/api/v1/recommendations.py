from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_farmer
from app.db.session import get_db
from app.models.farmer import Farmer
from app.models.produce_batch import ProduceBatch
from app.models.recommendation import Recommendation
from app.schemas.common import RecommendationHistoryResponse, RecommendationResponse

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("", response_model=list[RecommendationHistoryResponse])
def list_recommendations(
    produce_batch_id: int | None = Query(default=None),
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
) -> list[RecommendationHistoryResponse]:
    query = (
        db.query(Recommendation)
        .options(
            joinedload(Recommendation.options),
            joinedload(Recommendation.produce_batch).joinedload(ProduceBatch.crop),
            joinedload(Recommendation.recommended_market),
        )
        .filter(Recommendation.farmer_id == farmer.id)
    )
    if produce_batch_id is not None:
        query = query.filter(Recommendation.produce_batch_id == produce_batch_id)

    rows = query.order_by(Recommendation.created_at.desc()).all()
    result: list[RecommendationHistoryResponse] = []
    for rec in rows:
        batch = rec.produce_batch
        market = rec.recommended_market
        result.append(
            RecommendationHistoryResponse(
                id=rec.id,
                farmer_id=rec.farmer_id,
                produce_batch_id=rec.produce_batch_id,
                recommended_price=rec.recommended_price,
                recommended_time_start=rec.recommended_time_start,
                recommended_time_end=rec.recommended_time_end,
                recommended_market_id=rec.recommended_market_id,
                expected_revenue=rec.expected_revenue,
                created_at=rec.created_at,
                crop_name=batch.crop.name if batch and batch.crop else None,
                market_name=market.name if market else None,
                quantity_kg=batch.quantity if batch else None,
            )
        )
    return result


@router.get("/{recommendation_id}", response_model=RecommendationResponse)
def get_recommendation(
    recommendation_id: int,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
) -> Recommendation:
    recommendation = (
        db.query(Recommendation)
        .options(joinedload(Recommendation.options))
        .filter(Recommendation.id == recommendation_id, Recommendation.farmer_id == farmer.id)
        .first()
    )
    if recommendation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recommendation not found")
    return recommendation
