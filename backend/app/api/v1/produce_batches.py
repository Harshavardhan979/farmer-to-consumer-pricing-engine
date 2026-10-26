from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_farmer
from app.db.session import get_db
from app.models.enums import BatchStatus
from app.models.farmer import Farmer
from app.models.produce_batch import ProduceBatch
from app.schemas.common import (
    ProduceBatchCreateRequest,
    ProduceBatchResponse,
    ProduceBatchUpdateRequest,
    RecommendBatchResponse,
    RecommendationResponse,
    PredictionResponse,
)
from app.services.recommendation import generate_recommendation

router = APIRouter(prefix="/produce-batches", tags=["produce-batches"])


@router.get("", response_model=list[ProduceBatchResponse])
def list_batches(
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
) -> list[ProduceBatch]:
    return (
        db.query(ProduceBatch)
        .filter(ProduceBatch.farmer_id == farmer.id)
        .order_by(ProduceBatch.created_at.desc())
        .all()
    )


@router.post("", response_model=ProduceBatchResponse, status_code=status.HTTP_201_CREATED)
def create_batch(
    payload: ProduceBatchCreateRequest,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
) -> ProduceBatch:
    data = payload.model_dump()
    harvest_date = data.pop("harvest_date")
    batch = ProduceBatch(
        farmer_id=farmer.id,
        harvest_date=harvest_date.date(),
        status=BatchStatus.active,
        **data,
    )
    db.add(batch)
    db.commit()
    db.refresh(batch)
    return batch


@router.get("/{batch_id}", response_model=ProduceBatchResponse)
def get_batch(
    batch_id: int,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
) -> ProduceBatch:
    batch = db.get(ProduceBatch, batch_id)
    if batch is None or batch.farmer_id != farmer.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Produce batch not found")
    return batch


@router.patch("/{batch_id}", response_model=ProduceBatchResponse)
def update_batch(
    batch_id: int,
    payload: ProduceBatchUpdateRequest,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
) -> ProduceBatch:
    batch = db.get(ProduceBatch, batch_id)
    if batch is None or batch.farmer_id != farmer.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Produce batch not found")

    update_data = payload.model_dump(exclude_unset=True)
    if "status" in update_data and update_data["status"] is not None:
        update_data["status"] = BatchStatus(update_data["status"])

    for field, value in update_data.items():
        setattr(batch, field, value)

    db.commit()
    db.refresh(batch)
    return batch


@router.post("/{batch_id}/recommend", response_model=RecommendBatchResponse)
def recommend_for_batch(
    batch_id: int,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
) -> RecommendBatchResponse:
    batch = (
        db.query(ProduceBatch)
        .options(joinedload(ProduceBatch.farmer), joinedload(ProduceBatch.crop))
        .filter(ProduceBatch.id == batch_id, ProduceBatch.farmer_id == farmer.id)
        .first()
    )
    if batch is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Produce batch not found")

    try:
        recommendation, predictions, warnings = generate_recommendation(db, batch, farmer.id)
        db.commit()
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return RecommendBatchResponse(
        recommendation=RecommendationResponse.model_validate(recommendation),
        predictions=[PredictionResponse.model_validate(item) for item in predictions],
        warnings=warnings,
    )
