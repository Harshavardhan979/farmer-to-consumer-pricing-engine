from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_farmer
from app.db.session import get_db
from app.models.farmer import Farmer
from app.schemas.common import FarmerResponse, FarmerUpdateRequest

router = APIRouter(prefix="/farmers", tags=["farmers"])


@router.get("/me", response_model=FarmerResponse)
def get_my_profile(farmer: Farmer = Depends(get_current_farmer)) -> Farmer:
    return farmer


@router.patch("/me", response_model=FarmerResponse)
def update_my_profile(
    payload: FarmerUpdateRequest,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
) -> Farmer:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(farmer, field, value)
    db.commit()
    db.refresh(farmer)
    return farmer
