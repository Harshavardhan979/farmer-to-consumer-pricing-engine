from __future__ import annotations

import logging
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

import numpy as np
import pandas as pd
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.data.masters import fallback_arrivals_history
from app.features.arrivals_features import (
    ArrivalsFeatureError,
    ArrivalsObservation,
    build_arrivals_features,
)
from app.ml.registry import model_registry
from app.models.crop import Crop
from app.models.demand_data import DemandData
from app.models.enums import PredictionModelType
from app.models.market import Market
from app.models.market_price import MarketPrice

logger = logging.getLogger(__name__)


@dataclass
class ArrivalsPredictionOutput:
    predicted_arrivals_tonnes: float
    current_arrivals_tonnes: float
    model_version: str
    status: str
    warnings: list[str]
    features: dict[str, Any] | None = None
    error: str | None = None


def _load_arrivals_history(
    db: Session | None,
    crop: Crop,
    market: Market,
    limit: int = 60,
) -> list[ArrivalsObservation]:
    if db is None:
        return fallback_arrivals_history(crop, market)

    try:
        demand_rows = (
            db.query(DemandData)
            .filter(DemandData.crop_id == crop.id, DemandData.market_id == market.id)
            .order_by(DemandData.recorded_at.desc())
            .limit(limit)
            .all()
        )
        if demand_rows:
            observations: list[ArrivalsObservation] = []
            for row in reversed(demand_rows):
                if row.quantity_demanded is None:
                    continue
                observations.append(
                    ArrivalsObservation(
                        recorded_at=row.recorded_at,
                        arrivals_tonnes=float(row.quantity_demanded),
                    )
                )
            if observations:
                return observations

        price_rows = (
            db.query(MarketPrice)
            .filter(MarketPrice.crop_id == crop.id, MarketPrice.market_id == market.id)
            .order_by(MarketPrice.recorded_at.desc())
            .limit(limit)
            .all()
        )
        observations = []
        for row in reversed(price_rows):
            if row.market_arrivals is None:
                continue
            observations.append(
                ArrivalsObservation(
                    recorded_at=row.recorded_at,
                    arrivals_tonnes=float(row.market_arrivals),
                    min_price=float(row.min_price) if row.min_price else None,
                    max_price=float(row.max_price) if row.max_price else None,
                    modal_price=float(row.modal_price) if row.modal_price else None,
                )
            )
        if observations:
            return observations
    except SQLAlchemyError as exc:
        logger.warning("Arrivals history unavailable from database: %s", exc)

    return fallback_arrivals_history(crop, market)


def _latest_prices(db: Session | None, crop: Crop, market: Market) -> dict[str, float]:
    if db is not None:
        try:
            row = (
                db.query(MarketPrice)
                .filter(MarketPrice.crop_id == crop.id, MarketPrice.market_id == market.id)
                .order_by(MarketPrice.recorded_at.desc())
                .first()
            )
            if row:
                return {
                    "min_price": float(row.min_price or row.modal_price or 0),
                    "max_price": float(row.max_price or row.modal_price or 0),
                    "modal_price": float(row.modal_price or 0),
                }
        except SQLAlchemyError as exc:
            logger.warning("Latest prices unavailable from database: %s", exc)

    history = fallback_arrivals_history(crop, market)
    last = history[-1]
    return {
        "min_price": float(last.min_price or last.modal_price or 0),
        "max_price": float(last.max_price or last.modal_price or 0),
        "modal_price": float(last.modal_price or 0),
    }


def predict_arrivals(
    db: Session | None,
    crop: Crop,
    market: Market,
    prediction_date: datetime | None = None,
) -> ArrivalsPredictionOutput:
    when = prediction_date or datetime.now(timezone.utc)

    artifact = model_registry.load(PredictionModelType.demand)
    if artifact is None:
        return ArrivalsPredictionOutput(
            predicted_arrivals_tonnes=0,
            current_arrivals_tonnes=0,
            model_version="unavailable",
            status="model_unavailable",
            warnings=["Arrivals model artifact not loaded"],
            error="Arrivals model not available",
        )

    history = _load_arrivals_history(db, crop, market)
    current_prices = _latest_prices(db, crop, market)

    try:
        features = build_arrivals_features(history, when, current_prices)
    except ArrivalsFeatureError as exc:
        return ArrivalsPredictionOutput(
            predicted_arrivals_tonnes=0,
            current_arrivals_tonnes=0,
            model_version="demand_model",
            status=exc.status,
            warnings=[exc.message],
            error=exc.message,
        )

    feature_columns = artifact["feature_columns"]
    model = artifact["model"]
    prediction_transform = artifact.get("prediction_transform", "expm1")

    X = pd.DataFrame([{col: features[col] for col in feature_columns}])
    raw_prediction = float(model.predict(X)[0])

    if prediction_transform == "expm1":
        predicted = math.expm1(raw_prediction)
    else:
        predicted = raw_prediction

    current = features.get("Arrivals (Tonnes)", 0)

    return ArrivalsPredictionOutput(
        predicted_arrivals_tonnes=round(max(0, predicted), 2),
        current_arrivals_tonnes=round(current, 2),
        model_version="demand_model",
        status="ok",
        warnings=[],
        features=features,
    )
