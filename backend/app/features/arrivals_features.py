from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

import pandas as pd


class ArrivalsFeatureError(Exception):
    def __init__(self, message: str, status: str = "insufficient_history") -> None:
        super().__init__(message)
        self.status = status
        self.message = message


@dataclass
class ArrivalsObservation:
    recorded_at: datetime
    arrivals_tonnes: float
    min_price: float | None = None
    max_price: float | None = None
    modal_price: float | None = None


def compute_arrival_rolling_features(arrivals: pd.Series) -> dict[str, float | None]:
    """
    Rolling window logic for arrival features.
    Uses trailing windows ending at the most recent observation.
    Documented for future correction if training semantics differ.
    """
    n = len(arrivals)
    current = float(arrivals.iloc[-1])

    def lag(offset: int) -> float | None:
        idx = n - 1 - offset
        return float(arrivals.iloc[idx]) if idx >= 0 else None

    def ma(window: int) -> float | None:
        if n < window:
            return None
        return float(arrivals.iloc[-window:].mean())

    lag_1 = lag(1)
    arrival_change_1d = (current - lag_1) if lag_1 is not None else 0.0
    arrival_pct_change_1d = (arrival_change_1d / lag_1 * 100.0) if lag_1 and lag_1 != 0 else 0.0

    return {
        "Arrivals (Tonnes)": current,
        "arrival_lag_1": lag_1 if lag_1 is not None else current,
        "arrival_lag_2": lag(2) if lag(2) is not None else (lag_1 or current),
        "arrival_lag_3": lag(3) if lag(3) is not None else (lag(2) or lag_1 or current),
        "arrival_lag_7": lag(7) if lag(7) is not None else (lag(3) or current),
        "arrival_lag_14": lag(14) if lag(14) is not None else (lag(7) or current),
        "arrival_lag_30": lag(30) if lag(30) is not None else (lag(14) or current),
        "arrival_ma_3": ma(3) if ma(3) is not None else current,
        "arrival_ma_7": ma(7) if ma(7) is not None else (ma(3) or current),
        "arrival_ma_14": ma(14) if ma(14) is not None else (ma(7) or current),
        "arrival_change_1d": arrival_change_1d,
        "arrival_pct_change_1d": arrival_pct_change_1d,
    }


def build_arrivals_features(
    history: list[ArrivalsObservation],
    prediction_date: datetime,
    current_prices: dict[str, float],
) -> dict[str, Any]:
    """
    Build exact 23 features for Model 2 (demand/arrivals).

    Series key: State + District + Market + Variety
    """
    if not history:
        raise ArrivalsFeatureError("No historical arrival observations for this series")

    df = pd.DataFrame(
        [
            {
                "recorded_at": obs.recorded_at,
                "arrivals": obs.arrivals_tonnes,
                "min_price": obs.min_price,
                "max_price": obs.max_price,
                "modal_price": obs.modal_price,
            }
            for obs in sorted(history, key=lambda o: o.recorded_at)
        ]
    )
    df = df.drop_duplicates(subset=["recorded_at"], keep="last")

    if len(df) < 2:
        raise ArrivalsFeatureError(
            f"Insufficient arrival history: need at least 2 observations, got {len(df)}"
        )

    arrivals = df["arrivals"].astype(float)
    rolling = compute_arrival_rolling_features(arrivals)

    # Price lags from previous day
    min_price_lag_1 = float(df["min_price"].iloc[-2]) if df["min_price"].iloc[-2] is not None else current_prices.get("min_price", 0)
    max_price_lag_1 = float(df["max_price"].iloc[-2]) if df["max_price"].iloc[-2] is not None else current_prices.get("max_price", 0)
    modal_price_lag_1 = float(df["modal_price"].iloc[-2]) if df["modal_price"].iloc[-2] is not None else current_prices.get("modal_price", 0)

    when = prediction_date
    is_weekend = 1 if when.weekday() >= 5 else 0
    quarter = (when.month - 1) // 3 + 1

    features: dict[str, Any] = {
        **rolling,
        "Min Price (Rs./Quintal)": current_prices.get("min_price", modal_price_lag_1),
        "Max Price (Rs./Quintal)": current_prices.get("max_price", modal_price_lag_1),
        "Modal Price (Rs./Quintal)": current_prices.get("modal_price", modal_price_lag_1),
        "min_price_lag_1": min_price_lag_1,
        "max_price_lag_1": max_price_lag_1,
        "modal_price_lag_1": modal_price_lag_1,
        "day_of_week": when.weekday(),
        "day_of_month": when.day,
        "month": when.month,
        "quarter": quarter,
        "is_weekend": is_weekend,
    }

    return features
