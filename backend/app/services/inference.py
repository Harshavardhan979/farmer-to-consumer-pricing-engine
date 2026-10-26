from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

import joblib
import numpy as np
from sqlalchemy.orm import Session

from app.ml.registry import model_registry
from app.models.crop import Crop
from app.models.demand_data import DemandData
from app.models.enums import PredictionModelType, RiskLevel
from app.models.freshness_record import FreshnessRecord
from app.models.market import Market
from app.models.market_price import MarketPrice
from app.models.prediction import Prediction
from app.models.produce_batch import ProduceBatch
from app.services.arrivals_service import predict_arrivals
from app.services.price_service import predict_price as predict_price_service
from app.services.spoilage_service import (
    SUPPORTED_FRUITS,
    SpoilageInput,
    enrich_spoilage_inputs,
    predict_spoilage,
)
from app.services.units import price_to_kg


@dataclass
class InferenceResult:
    predictions: list[Prediction]
    warnings: list[str]


@dataclass
class PricePredictionResult:
    prediction: Prediction
    predicted_price_kg: Decimal
    warnings: list[str]
    model_version: str


registry = model_registry


def _latest_freshness(db: Session, batch_id: int) -> FreshnessRecord | None:
    return (
        db.query(FreshnessRecord)
        .filter(FreshnessRecord.produce_batch_id == batch_id)
        .order_by(FreshnessRecord.recorded_at.desc())
        .first()
    )


def _latest_market_price(
    db: Session,
    crop_id: int,
    market_id: int,
    variety: str = "",
    grade: str = "",
) -> MarketPrice | None:
    query = db.query(MarketPrice).filter(
        MarketPrice.crop_id == crop_id,
        MarketPrice.market_id == market_id,
    )
    if variety:
        query = query.filter(MarketPrice.variety == variety)
    if grade:
        query = query.filter(MarketPrice.grade == grade)
    return query.order_by(MarketPrice.recorded_at.desc()).first()


def _latest_demand(db: Session, crop_id: int, market_id: int) -> DemandData | None:
    return (
        db.query(DemandData)
        .filter(DemandData.crop_id == crop_id, DemandData.market_id == market_id)
        .order_by(DemandData.recorded_at.desc())
        .first()
    )


def _modal_price_per_kg(market_price: MarketPrice | None, fallback: Decimal | None = None) -> Decimal:
    if market_price and market_price.modal_price is not None:
        converted = price_to_kg(market_price.modal_price, market_price.price_unit)
        if converted is not None:
            return converted
    if fallback is not None:
        return fallback
    return Decimal("0")


def build_price_feature_metadata(
    crop: Crop,
    market: Market,
    market_price: MarketPrice | None,
    variety: str = "",
    grade: str = "",
    prediction_date: datetime | None = None,
) -> dict[str, Any]:
    when = prediction_date or datetime.now(timezone.utc)
    modal_kg = _modal_price_per_kg(market_price)
    min_kg = (
        price_to_kg(market_price.min_price, market_price.price_unit)
        if market_price and market_price.min_price is not None
        else None
    )
    max_kg = (
        price_to_kg(market_price.max_price, market_price.price_unit)
        if market_price and market_price.max_price is not None
        else None
    )

    return {
        "crop_id": crop.id,
        "crop_code": crop.code,
        "category": crop.category.value if crop.category else None,
        "market_id": market.id,
        "state": market.state,
        "district": market.district,
        "variety": variety,
        "grade": grade,
        "modal_price_per_kg": float(modal_kg),
        "min_price_per_kg": float(min_kg) if min_kg is not None else None,
        "max_price_per_kg": float(max_kg) if max_kg is not None else None,
        "day_of_week": when.weekday(),
        "month": when.month,
    }


def build_price_feature_vector(metadata: dict[str, Any]) -> np.ndarray:
    return np.array(
        [
            metadata["crop_id"],
            metadata["modal_price_per_kg"],
            metadata["min_price_per_kg"] or metadata["modal_price_per_kg"],
            metadata["max_price_per_kg"] or metadata["modal_price_per_kg"],
            metadata["day_of_week"],
            metadata["month"],
            float(metadata.get("latitude") or 0),
            float(metadata.get("longitude") or 0),
        ]
    ).reshape(1, -1)


def _risk_from_value(value: float) -> RiskLevel:
    if value >= 0.66:
        return RiskLevel.high
    if value >= 0.33:
        return RiskLevel.medium
    return RiskLevel.low


def _crop_to_spoilage_fruit(crop: Crop) -> str | None:
    name = (crop.name or "").strip()
    titled = name.title()
    if titled in SUPPORTED_FRUITS:
        return titled
    lowered = name.lower()
    for fruit in SUPPORTED_FRUITS:
        if fruit.lower() in lowered:
            return fruit
    return None


def _storage_climate(batch: ProduceBatch) -> tuple[float, float]:
    storage = (batch.storage_condition or "").lower()
    if "cold" in storage:
        return 8.0, 85.0
    if "room" in storage:
        return 26.0, 65.0
    return 28.0, 70.0


def run_price_prediction(
    db: Session,
    crop: Crop,
    market: Market,
    variety: str = "",
    grade: str = "",
    prediction_date: datetime | None = None,
) -> PricePredictionResult:
    now = prediction_date or datetime.now(timezone.utc)
    target_at = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)

    result = predict_price_service(db, crop, market, variety, now)
    predicted_kg = Decimal(str(result.predicted_price_inr_per_kg))
    confidence = Decimal(str(result.confidence)) if result.confidence else None

    prediction = Prediction(
        produce_batch_id=None,
        crop_id=crop.id,
        market_id=market.id,
        model_type=PredictionModelType.price,
        model_version=result.model_version,
        predicted_at=now,
        target_at=target_at,
        predicted_value=predicted_kg,
        value_unit="INR/kg",
        confidence=confidence,
        payload={"features": result.features, "status": result.status},
    )
    db.add(prediction)
    db.flush()

    return PricePredictionResult(
        prediction=prediction,
        predicted_price_kg=predicted_kg,
        warnings=result.warnings,
        model_version=result.model_version,
    )


def run_batch_inference(db: Session, batch: ProduceBatch, markets: list[Market]) -> InferenceResult:
    predictions: list[Prediction] = []
    warnings: list[str] = []
    now = datetime.now(timezone.utc)
    crop = batch.crop
    freshness = _latest_freshness(db, batch.id)
    freshness_score = float(freshness.freshness_score if freshness else batch.initial_freshness)

    for market in markets:
        market_price = _latest_market_price(db, batch.crop_id, market.id)
        demand = _latest_demand(db, batch.crop_id, market.id)

        price_out = predict_price_service(db, crop, market, variety="", prediction_date=now)
        if price_out.status == "ok":
            price_value = float(price_out.predicted_price_inr_per_kg)
            price_version = price_out.model_version
            price_confidence = price_out.confidence
            price_payload: dict | None = {"features": price_out.features, "status": price_out.status}
        else:
            warnings.append(
                f"Price model fallback for market {market.id}: {price_out.error or price_out.status}"
            )
            price_value, price_confidence, price_payload = _heuristic_prediction(
                PredictionModelType.price, batch, crop, market, freshness, market_price, demand
            )
            price_version = "heuristic-v1"

        arrivals_out = predict_arrivals(db, crop, market, prediction_date=now)
        if arrivals_out.status == "ok":
            # Optimizer expects demand in kg; arrivals model outputs tonnes.
            demand_value = float(arrivals_out.predicted_arrivals_tonnes) * 1000.0
            demand_version = arrivals_out.model_version
            demand_confidence = None
            demand_payload: dict | None = {"features": arrivals_out.features, "status": arrivals_out.status}
        else:
            warnings.append(
                f"Demand model fallback for market {market.id}: {arrivals_out.error or arrivals_out.status}"
            )
            demand_value, demand_confidence, demand_payload = _heuristic_prediction(
                PredictionModelType.demand, batch, crop, market, freshness, market_price, demand
            )
            demand_version = "heuristic-v1"

        spoilage_fruit = _crop_to_spoilage_fruit(crop)
        temp, humidity = _storage_climate(batch)
        spoilage_inputs, spoilage_warnings = enrich_spoilage_inputs(
            SpoilageInput(temp=temp, humidity=humidity, fruit=spoilage_fruit),
            cloud_cover_pct=None,
        )
        warnings.extend(spoilage_warnings)
        spoilage_out = predict_spoilage(spoilage_inputs)
        if spoilage_out.status == "ok":
            spoilage_value = spoilage_out.spoilage_probability
            spoilage_version = "spoilage_model-model-4"
            spoilage_confidence = None
            spoilage_payload: dict | None = {"risk_level": spoilage_out.risk_level}
            try:
                spoilage_class = RiskLevel(spoilage_out.risk_level)
            except ValueError:
                spoilage_class = _risk_from_value(spoilage_value)
        else:
            warnings.append(
                f"Spoilage fallback for market {market.id}: {spoilage_out.error or spoilage_out.status}"
            )
            spoilage_value, spoilage_confidence, spoilage_payload = _heuristic_prediction(
                PredictionModelType.spoilage, batch, crop, market, freshness, market_price, demand
            )
            spoilage_version = "heuristic-v1"
            spoilage_class = _risk_from_value(spoilage_value)

        model_outputs: list[tuple[PredictionModelType, float, str, str, float | None, dict | None, RiskLevel | None]] = [
            (
                PredictionModelType.price,
                price_value,
                "INR/kg",
                price_version,
                price_confidence,
                price_payload,
                None,
            ),
            (
                PredictionModelType.demand,
                demand_value,
                "kg",
                demand_version,
                demand_confidence,
                demand_payload,
                None,
            ),
            (
                PredictionModelType.freshness,
                freshness_score,
                "percent",
                "batch-freshness-v1",
                0.8 if freshness else 0.65,
                {"source": "freshness_record" if freshness else "initial_freshness"},
                None,
            ),
            (
                PredictionModelType.spoilage,
                spoilage_value,
                "score",
                spoilage_version,
                spoilage_confidence,
                spoilage_payload,
                spoilage_class,
            ),
        ]

        for model_type, value, value_unit, model_version, confidence, payload, predicted_class in model_outputs:
            prediction = Prediction(
                produce_batch_id=batch.id,
                crop_id=batch.crop_id,
                market_id=market.id,
                model_type=model_type,
                model_version=model_version,
                predicted_at=now,
                target_at=now + timedelta(hours=6),
                predicted_value=Decimal(str(round(value, 4))),
                value_unit=value_unit,
                predicted_class=predicted_class,
                confidence=Decimal(str(round(confidence, 4))) if confidence is not None else None,
                payload=payload,
            )
            db.add(prediction)
            predictions.append(prediction)

    db.flush()
    return InferenceResult(predictions=predictions, warnings=sorted(set(warnings)))


def _heuristic_prediction(
    model_type: PredictionModelType,
    batch: ProduceBatch,
    crop: Crop,
    market: Market,
    freshness: FreshnessRecord | None,
    market_price: MarketPrice | None,
    demand: DemandData | None,
) -> tuple[float, float | None, dict | None]:
    freshness_score = float(freshness.freshness_score if freshness else batch.initial_freshness)
    modal_price = float(_modal_price_per_kg(market_price, batch.farmer_min_price))
    demand_qty = float(demand.quantity_demanded if demand and demand.quantity_demanded else batch.quantity * Decimal("0.8"))

    if model_type == PredictionModelType.price:
        return modal_price, 0.75, {"source": "market_modal_price"}
    if model_type == PredictionModelType.demand:
        return demand_qty, 0.7, {"source": "latest_demand_or_batch_ratio"}
    if model_type == PredictionModelType.freshness:
        return freshness_score, 0.8, {"source": "latest_freshness"}
    if model_type == PredictionModelType.spoilage:
        spoilage_score = max(0.0, min(1.0, (100.0 - freshness_score) / 100.0))
        return spoilage_score, 0.7, {"source": "freshness_inverse"}
    return 0.0, None, None
