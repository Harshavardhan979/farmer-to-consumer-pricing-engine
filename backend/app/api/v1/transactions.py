from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_farmer
from app.db.session import get_db
from app.models.enums import BatchStatus
from app.models.farmer import Farmer
from app.models.produce_batch import ProduceBatch
from app.models.transaction import Transaction
from app.schemas.common import TransactionCreateRequest, TransactionResponse

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("", response_model=list[TransactionResponse])
def list_transactions(
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
) -> list[Transaction]:
    return (
        db.query(Transaction)
        .filter(Transaction.farmer_id == farmer.id)
        .order_by(Transaction.sold_at.desc())
        .all()
    )


@router.post("", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
def create_transaction(
    payload: TransactionCreateRequest,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
) -> Transaction:
    batch = db.get(ProduceBatch, payload.produce_batch_id)
    if batch is None or batch.farmer_id != farmer.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Produce batch not found")

    if payload.quantity_sold > batch.quantity:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Quantity sold exceeds batch quantity")

    total_revenue = payload.quantity_sold * payload.selling_price
    total_cost = (
        (payload.transport_cost or Decimal("0"))
        + (payload.storage_cost or Decimal("0"))
        + (payload.other_cost or Decimal("0"))
        + (batch.production_cost or Decimal("0"))
    )
    profit = total_revenue - total_cost

    transaction = Transaction(
        farmer_id=farmer.id,
        produce_batch_id=batch.id,
        market_id=payload.market_id,
        recommendation_id=payload.recommendation_id,
        quantity_sold=payload.quantity_sold,
        selling_price=payload.selling_price,
        total_revenue=total_revenue,
        transport_cost=payload.transport_cost,
        storage_cost=payload.storage_cost,
        other_cost=payload.other_cost,
        profit=profit,
        sold_at=payload.sold_at,
    )
    db.add(transaction)

    remaining_qty = batch.quantity - payload.quantity_sold
    batch.quantity = remaining_qty
    if remaining_qty <= 0:
        batch.status = BatchStatus.sold
    else:
        batch.status = BatchStatus.partially_sold

    db.commit()
    db.refresh(transaction)
    return transaction
