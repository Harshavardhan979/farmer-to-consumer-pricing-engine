from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

import numpy as np
import pandas as pd


class PriceFeatureError(Exception):
    def __init__(self, message: str, status: str = "insufficient_history") -> None:
        super().__init__(message)
        self.status = status
        self.message = message


@dataclass
class PriceObservation:
    recorded_at: datetime
    modal_price: float
    min_price: float | None = None
    max_price: float | None = None


def _compute_rolling(series: pd.Series, window: int, fn: str) -> float | None:
    if len(series) < window:
        return None
    window_data = series.iloc[-window:]
    if fn == "mean":
        return float(window_data.mean())
    if fn == "std":
        return float(window_data.std()) if len(window_data) > 1 else 0.0
    return None


def build_price_features(
    history: list[PriceObservation],
    prediction_date: datetime,
    state: str,
    district: str,
    market: str,
    commodity: str,
    variety: str,
) -> dict[str, Any]:
    """
    Build exact feature set for Model 1 from historical price observations.

    Series key: State + District + Market + Commodity + Variety
    Requires at least 1 observation for current_price; lags need sufficient history.
    """
    if not history:
        raise PriceFeatureError(
            "No historical price observations for this market series",
            status="no_history",
        )

    df = pd.DataFrame(
        [
            {
                "recorded_at": obs.recorded_at,
                "modal_price": obs.modal_price,
                "min_price": obs.min_price or obs.modal_price,
                "max_price": obs.max_price or obs.modal_price,
            }
            for obs in sorted(history, key=lambda o: o.recorded_at)
        ]
    )
    df = df.drop_duplicates(subset=["recorded_at"], keep="last")

    prices = df["modal_price"].astype(float)
    current_price = float(prices.iloc[-1])

    if len(prices) < 2:
        raise PriceFeatureError(
            f"Insufficient history: need at least 2 observations, got {len(prices)}",
            status="insufficient_history",
        )

    lag_1 = float(prices.iloc[-2]) if len(prices) >= 2 else None
    lag_2 = float(prices.iloc[-3]) if len(prices) >= 3 else None
    lag_3 = float(prices.iloc[-4]) if len(prices) >= 4 else None

    if lag_1 is None:
        raise PriceFeatureError("Cannot compute lag_1; insufficient history")

    rolling_mean_3 = _compute_rolling(prices, 3, "mean")
    rolling_mean_7 = _compute_rolling(prices, 7, "mean")
    rolling_std_7 = _compute_rolling(prices, 7, "std")

    if rolling_mean_3 is None:
        raise PriceFeatureError("Cannot compute rolling_mean_3; need at least 3 observations")

    price_change = current_price - lag_1
    price_change_pct = (price_change / lag_1 * 100.0) if lag_1 != 0 else 0.0

    # days_since_previous
    last_date = df["recorded_at"].iloc[-1]
    prev_date = df["recorded_at"].iloc[-2]
    days_since_previous = (last_date - prev_date).days
    if days_since_previous <= 0:
        days_since_previous = 1

    when = prediction_date
    features: dict[str, Any] = {
        "current_price": current_price,
        "lag_1": lag_1,
        "lag_2": lag_2 if lag_2 is not None else lag_1,
        "lag_3": lag_3 if lag_3 is not None else (lag_2 or lag_1),
        "rolling_mean_3": rolling_mean_3,
        "rolling_mean_7": rolling_mean_7 if rolling_mean_7 is not None else rolling_mean_3,
        "rolling_std_7": rolling_std_7 if rolling_std_7 is not None else 0.0,
        "price_change": price_change,
        "price_change_pct": price_change_pct,
        "day_of_week": when.weekday(),
        "month": when.month,
        "day_of_month": when.day,
        "days_since_previous": days_since_previous,
        "STATE": state,
        "District Name": district,
        "Market Name": market,
        "Commodity": commodity,
        "Variety": variety,
    }

    return features


def features_to_dataframe(
    features: dict[str, Any],
    feature_columns: list[str],
    categorical_columns: list[str],
) -> pd.DataFrame:
    row = {col: features.get(col) for col in feature_columns + categorical_columns}
    return pd.DataFrame([row])
