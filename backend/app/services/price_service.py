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

from app.data.masters import fallback_price_history
from app.features.price_features import (
    PriceFeatureError,
    PriceObservation,
    build_price_features,
    features_to_dataframe,
)
from app.ml.registry import model_registry
from app.models.crop import Crop
from app.models.enums import PredictionModelType
from app.models.market import Market
from app.models.market_price import MarketPrice
from app.services.units import price_to_kg

logger = logging.getLogger(__name__)


@dataclass
class PricePredictionOutput:
    predicted_price_inr_per_quintal: float
    predicted_price_inr_per_kg: float
    current_price_inr_per_quintal: float
    confidence: float | None
    model_version: str
    status: str
    warnings: list[str]
    features: dict[str, Any] | None = None
    error: str | None = None


def _load_price_history(
    db: Session | None,
    crop: Crop,
    market: Market,
    variety: str,
    limit: int = 60,
) -> list[PriceObservation]:
    if db is None:
        return fallback_price_history(crop, market)

    try:
        query = db.query(MarketPrice).filter(
            MarketPrice.crop_id == crop.id,
            MarketPrice.market_id == market.id,
        )
        if variety:
            query = query.filter(MarketPrice.variety == variety)
        rows = query.order_by(MarketPrice.recorded_at.desc()).limit(limit).all()
    except SQLAlchemyError as exc:
        logger.warning("Price history unavailable from database: %s", exc)
        return fallback_price_history(crop, market)
    observations: list[PriceObservation] = []
    for row in reversed(rows):
        if row.modal_price is None:
            continue
        observations.append(
            PriceObservation(
                recorded_at=row.recorded_at,
                modal_price=float(row.modal_price),
                min_price=float(row.min_price) if row.min_price else None,
                max_price=float(row.max_price) if row.max_price else None,
            )
        )
    if observations:
        return observations
    return fallback_price_history(crop, market)


def predict_price(
    db: Session | None,
    crop: Crop,
    market: Market,
    variety: str = "",
    prediction_date: datetime | None = None,
) -> PricePredictionOutput:
    warnings: list[str] = []
    when = prediction_date or datetime.now(timezone.utc)

    artifact = model_registry.load(PredictionModelType.price)
    if artifact is None:
        return PricePredictionOutput(
            predicted_price_inr_per_quintal=0,
            predicted_price_inr_per_kg=0,
            current_price_inr_per_quintal=0,
            confidence=None,
            model_version="unavailable",
            status="model_unavailable",
            warnings=["Price model artifact not loaded"],
            error="Price model not available",
        )

    history = _load_price_history(db, crop, market, variety)
    try:
        features = build_price_features(
            history=history,
            prediction_date=when,
            state=market.state or "",
            district=market.district or "",
            market=market.name,
            commodity=crop.name,
            variety=variety,
        )
    except PriceFeatureError as exc:
        return PricePredictionOutput(
            predicted_price_inr_per_quintal=0,
            predicted_price_inr_per_kg=0,
            current_price_inr_per_quintal=0,
            confidence=None,
            model_version="price_model-model-1",
            status=exc.status,
            warnings=[exc.message],
            error=exc.message,
        )

    feature_columns = artifact["feature_columns"]
    categorical_columns = artifact["categorical_columns"]
    preprocessor = artifact["preprocessor"]
    model = artifact["model"]

    df = features_to_dataframe(features, feature_columns, categorical_columns)
    X = preprocessor.transform(df)
    predicted_log_ratio = float(model.predict(X)[0])
    current_price = features["current_price"]
    predicted_quintal = current_price * math.exp(predicted_log_ratio)
    predicted_kg = float(price_to_kg(Decimal(str(predicted_quintal)), "INR/quintal") or 0)

    return PricePredictionOutput(
        predicted_price_inr_per_quintal=round(predicted_quintal, 2),
        predicted_price_inr_per_kg=round(predicted_kg, 2),
        current_price_inr_per_quintal=round(current_price, 2),
        confidence=None,
        model_version="price_model-model-1",
        status="ok",
        warnings=warnings,
        features=features,
    )
