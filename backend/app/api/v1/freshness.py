from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_farmer
from app.db.session import get_db
from app.models.farmer import Farmer
from app.models.freshness_record import FreshnessRecord
from app.models.produce_batch import ProduceBatch
from app.schemas.common import FreshnessRecordCreateRequest, FreshnessRecordResponse

router = APIRouter(prefix="/produce-batches/{batch_id}/freshness", tags=["freshness"])


@router.get("", response_model=list[FreshnessRecordResponse])
def list_freshness_records(
    batch_id: int,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
) -> list[FreshnessRecord]:
    batch = db.get(ProduceBatch, batch_id)
    if batch is None or batch.farmer_id != farmer.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Produce batch not found")

    return (
        db.query(FreshnessRecord)
        .filter(FreshnessRecord.produce_batch_id == batch_id)
        .order_by(FreshnessRecord.recorded_at.asc())
        .all()
    )


@router.post("", response_model=FreshnessRecordResponse, status_code=status.HTTP_201_CREATED)
def create_freshness_record(
    batch_id: int,
    payload: FreshnessRecordCreateRequest,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
) -> FreshnessRecord:
    batch = db.get(ProduceBatch, batch_id)
    if batch is None or batch.farmer_id != farmer.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Produce batch not found")

    record = FreshnessRecord(produce_batch_id=batch_id, **payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record
