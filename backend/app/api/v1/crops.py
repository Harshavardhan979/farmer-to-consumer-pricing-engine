from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.crop import Crop
from app.models.enums import CropCategory
from app.models.user import User
from app.schemas.common import CropCreateRequest, CropResponse

router = APIRouter(prefix="/crops", tags=["crops"])


@router.get("", response_model=list[CropResponse])
def list_crops(
    is_active: bool | None = Query(default=True),
    category: CropCategory | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[Crop]:
    query = db.query(Crop)
    if is_active is not None:
        query = query.filter(Crop.is_active.is_(is_active))
    if category is not None:
        query = query.filter(Crop.category == category)
    return query.order_by(Crop.name).all()


@router.get("/{crop_id}", response_model=CropResponse)
def get_crop(crop_id: int, db: Session = Depends(get_db)) -> Crop:
    crop = db.get(Crop, crop_id)
    if crop is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop not found")
    return crop


@router.post("", response_model=CropResponse, status_code=status.HTTP_201_CREATED)
def create_crop(
    payload: CropCreateRequest,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Crop:
    crop = Crop(**payload.model_dump())
    db.add(crop)
    db.commit()
    db.refresh(crop)
    return crop
