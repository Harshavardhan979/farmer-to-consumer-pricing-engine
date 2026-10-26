from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.crop import Crop
from app.models.market import Market
from app.schemas.prediction import (
    ArrivalsPredictRequest,
    ArrivalsPredictResponse,
    FreshnessPredictResponse,
    PricePredictRequest,
    PricePredictResponse,
    SpoilagePredictRequest,
    SpoilagePredictResponse,
)
from app.services.arrivals_service import predict_arrivals
from app.services.freshness_service import predict_freshness
from app.services.price_service import predict_price
from app.services.spoilage_service import SpoilageInput, predict_spoilage

router = APIRouter(prefix="/predict", tags=["predict"])

MAX_IMAGE_SIZE = 5 * 1024 * 1024
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}


@router.post("/price", response_model=PricePredictResponse)
def predict_price_endpoint(
    payload: PricePredictRequest,
    db: Session = Depends(get_db),
) -> PricePredictResponse:
    crop = db.query(Crop).filter(Crop.id == payload.crop_id).first()
    market = db.query(Market).filter(Market.id == payload.market_id).first()
    if not crop or not market:
        return PricePredictResponse(
            predicted_price_inr_per_quintal=0,
            predicted_price_inr_per_kg=0,
            current_price_inr_per_quintal=0,
            status="not_found",
            model_version="",
            error="Crop or market not found",
        )
    result = predict_price(db, crop, market, payload.variety, payload.prediction_date)
    return PricePredictResponse(
        predicted_price_inr_per_quintal=result.predicted_price_inr_per_quintal,
        predicted_price_inr_per_kg=result.predicted_price_inr_per_kg,
        current_price_inr_per_quintal=result.current_price_inr_per_quintal,
        status=result.status,
        model_version=result.model_version,
        warnings=result.warnings,
        error=result.error,
    )


@router.post("/arrivals", response_model=ArrivalsPredictResponse)
def predict_arrivals_endpoint(
    payload: ArrivalsPredictRequest,
    db: Session = Depends(get_db),
) -> ArrivalsPredictResponse:
    crop = db.query(Crop).filter(Crop.id == payload.crop_id).first()
    market = db.query(Market).filter(Market.id == payload.market_id).first()
    if not crop or not market:
        return ArrivalsPredictResponse(
            predicted_arrivals_tonnes=0,
            current_arrivals_tonnes=0,
            status="not_found",
            model_version="",
            error="Crop or market not found",
        )
    result = predict_arrivals(db, crop, market, payload.prediction_date)
    return ArrivalsPredictResponse(
        predicted_arrivals_tonnes=result.predicted_arrivals_tonnes,
        current_arrivals_tonnes=result.current_arrivals_tonnes,
        status=result.status,
        model_version=result.model_version,
        warnings=result.warnings,
        error=result.error,
    )


@router.post("/freshness", response_model=FreshnessPredictResponse)
async def predict_freshness_endpoint(
    image: UploadFile = File(...),
) -> FreshnessPredictResponse:
    if image.content_type not in ALLOWED_IMAGE_TYPES:
        return FreshnessPredictResponse(
            class_name="",
            crop="",
            freshness_state="",
            confidence=0,
            probabilities={},
            status="invalid_input",
            error=f"Invalid image type: {image.content_type}",
        )
    content = await image.read()
    if len(content) > MAX_IMAGE_SIZE:
        return FreshnessPredictResponse(
            class_name="",
            crop="",
            freshness_state="",
            confidence=0,
            probabilities={},
            status="invalid_input",
            error="Image exceeds 5MB limit",
        )
    result = predict_freshness(content)
    return FreshnessPredictResponse(
        class_name=result.class_name,
        crop=result.crop,
        freshness_state=result.freshness_state,
        confidence=result.confidence,
        probabilities=result.probabilities,
        status=result.status,
        error=result.error,
    )


@router.post("/spoilage", response_model=SpoilagePredictResponse)
def predict_spoilage_endpoint(payload: SpoilagePredictRequest) -> SpoilagePredictResponse:
    inputs = SpoilageInput(
        temp=payload.temp,
        humidity=payload.humidity,
        light=payload.light,
        co2=payload.co2,
        fruit=payload.fruit,
    )
    result = predict_spoilage(inputs)
    return SpoilagePredictResponse(
        spoilage_probability=result.spoilage_probability,
        risk_level=result.risk_level,
        status=result.status,
        error=result.error,
    )
