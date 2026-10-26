from fastapi import APIRouter, Depends
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.data.masters import build_fallback_markets, find_fallback_crop
from app.db.session import get_db
from app.models.crop import Crop
from app.models.market import Market
from app.optimization.optimizer import OptimizationEngine
from app.schemas.recommendation import (
    AlternativeMarket,
    MarketSummary,
    RecommendRequest,
    RecommendResponse,
    RecommendationDetail,
    SellingWindowResponse,
    SpoilageAssessmentResponse,
)
from app.services.spoilage_service import (
    SpoilageInput,
    SpoilagePredictionOutput,
    enrich_spoilage_inputs,
    predict_spoilage,
)
from app.services.weather_service import get_current_weather

router = APIRouter(tags=["recommend"])
_engine = OptimizationEngine()


def _spoilage_assessment_response(
    output: SpoilagePredictionOutput | None,
) -> SpoilageAssessmentResponse:
    if output is None:
        return SpoilageAssessmentResponse(
            status="skipped",
            detail="Spoilage model was not run (weather unavailable).",
        )
    if output.status == "ok":
        return SpoilageAssessmentResponse(
            status="ok",
            spoilage_probability=output.spoilage_probability,
            risk_level=output.risk_level,
        )
    detail = output.error or "Spoilage prediction unavailable."
    if output.status == "insufficient_environmental_inputs":
        detail = (
            "Model 4 needs Light and CO₂ sensor readings in addition to temperature and humidity. "
            "OpenWeather does not provide those, so spoilage risk cannot be computed yet."
        )
    elif output.status == "unsupported_fruit":
        detail = (
            "Spoilage model only supports Banana, Orange, Pineapple, and Tomato. "
            f"{detail}"
        )
    return SpoilageAssessmentResponse(
        status=output.status,
        error=output.error,
        detail=detail,
    )


def _candidate_to_detail(candidate) -> RecommendationDetail:
    return RecommendationDetail(
        market=MarketSummary(
            market=candidate.market.name,
            state=candidate.market.state,
            district=candidate.market.district,
            market_id=candidate.market.id,
        ),
        selling_window=SellingWindowResponse(
            start=candidate.selling_window_start,
            end=candidate.selling_window_end,
        ),
        predicted_price_inr_per_quintal=candidate.predicted_price_inr_per_quintal,
        predicted_price_inr_per_kg=candidate.predicted_price_inr_per_kg,
        quantity_kg=candidate.quantity_kg,
        gross_revenue_inr=candidate.gross_revenue_inr,
        transport_cost_inr=candidate.transport_cost_inr,
        net_payout_inr=candidate.net_payout_inr,
        predicted_arrivals_tonnes=candidate.predicted_arrivals_tonnes,
        distance_km=candidate.distance_km,
        travel_time_minutes=candidate.travel_time_minutes,
        confidence=candidate.confidence,
        freshness=(
            {
                "state": candidate.freshness.freshness_state,
                "confidence": candidate.freshness.confidence,
            }
            if candidate.freshness and candidate.freshness.status == "ok"
            else None
        ),
        spoilage=(
            {
                "probability": candidate.spoilage.spoilage_probability,
                "risk": candidate.spoilage.risk_level,
            }
            if candidate.spoilage and candidate.spoilage.status == "ok"
            else None
        ),
        score=candidate.score,
    )


def _load_crop_and_markets(db: Session, crop_name: str) -> tuple[Crop | None, list[Market], list[str]]:
    warnings: list[str] = []
    try:
        crop = db.query(Crop).filter(Crop.name.ilike(crop_name)).first()
        if not crop:
            crop = db.query(Crop).filter(Crop.code.ilike(crop_name)).first()
        markets = db.query(Market).filter(Market.is_active.is_(True)).all()
        if crop and markets:
            return crop, markets, warnings
    except SQLAlchemyError:
        db.rollback()
        warnings.append("Database unavailable; using built-in crop and market masters.")

    crop = find_fallback_crop(crop_name)
    markets = build_fallback_markets()
    if crop and not warnings:
        warnings.append("Crop/market master missing in database; using built-in masters.")
    return crop, markets, warnings


@router.post("/recommend", response_model=RecommendResponse)
async def recommend(payload: RecommendRequest, db: Session = Depends(get_db)) -> RecommendResponse:
    crop, markets, master_warnings = _load_crop_and_markets(db, payload.crop)

    if not crop:
        return RecommendResponse(
            request_id="",
            recommendation=None,
            alternatives=[],
            explanation=[f"Crop '{payload.crop}' not found in market master."],
            data_sources=[],
            warnings=[f"Unknown crop: {payload.crop}", *master_warnings],
        )

    weather_resp = await get_current_weather(payload.latitude, payload.longitude)
    spoilage = None
    spoilage_warnings: list[str] = []
    if weather_resp.has_usable_data() and weather_resp.data:
        spoilage_inputs, spoilage_warnings = enrich_spoilage_inputs(
            SpoilageInput(
                temp=weather_resp.data.get("temperature_c"),
                humidity=weather_resp.data.get("humidity_pct"),
                light=None,
                co2=None,
                fruit=payload.crop,
            ),
            cloud_cover_pct=weather_resp.data.get("cloud_cover_pct"),
        )
        spoilage = predict_spoilage(spoilage_inputs)

    db_for_eval = None if any("Database unavailable" in warning for warning in master_warnings) else db
    result = await _engine.evaluate(
        db=db_for_eval,
        crop=crop,
        markets=markets,
        quantity_kg=payload.quantity_kg,
        harvest_datetime=payload.harvest_datetime,
        latitude=payload.latitude,
        longitude=payload.longitude,
        minimum_price_inr_per_kg=payload.minimum_price_inr_per_kg,
        storage_available=payload.storage_available,
        transport_available=payload.transport_available,
        spoilage=spoilage,
    )

    recommendation = _candidate_to_detail(result.recommendation) if result.recommendation else None
    alternatives = [
        AlternativeMarket(
            market=alt.market.name,
            state=alt.market.state,
            district=alt.market.district,
            predicted_price_inr_per_kg=alt.predicted_price_inr_per_kg,
            distance_km=alt.distance_km,
            transport_cost_inr=alt.transport_cost_inr,
            net_payout_inr=alt.net_payout_inr,
            risk_level=alt.spoilage.risk_level if alt.spoilage else None,
            score=alt.score,
        )
        for alt in result.alternatives
    ]

    data_sources = list(result.data_sources)
    if weather_resp.has_usable_data():
        data_sources.append({"type": "weather", "source": weather_resp.source, "status": weather_resp.status})

    spoilage_response = _spoilage_assessment_response(spoilage)
    combined_warnings = list(
        dict.fromkeys([*master_warnings, *spoilage_warnings, *result.warnings])
    )
    if spoilage_response.status != "ok" and spoilage_response.detail:
        combined_warnings.append(spoilage_response.detail)

    return RecommendResponse(
        request_id=result.request_id,
        recommendation=recommendation,
        alternatives=alternatives,
        explanation=result.explanation,
        data_sources=data_sources,
        warnings=combined_warnings,
        spoilage_assessment=spoilage_response,
    )
