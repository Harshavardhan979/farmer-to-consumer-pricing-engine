from datetime import datetime, timezone

import pytest

from app.features.arrivals_features import ArrivalsFeatureError, ArrivalsObservation, build_arrivals_features


def _make_history(n: int) -> list[ArrivalsObservation]:
    base = datetime(2025, 1, 1, tzinfo=timezone.utc)
    return [
        ArrivalsObservation(
            recorded_at=base.replace(day=i + 1),
            arrivals_tonnes=100.0 + i * 5,
            min_price=2000 + i,
            max_price=2200 + i,
            modal_price=2100 + i,
        )
        for i in range(n)
    ]


def test_build_arrivals_features_success():
    history = _make_history(5)
    features = build_arrivals_features(
        history=history,
        prediction_date=datetime(2025, 1, 6, tzinfo=timezone.utc),
        current_prices={"min_price": 2050, "max_price": 2250, "modal_price": 2150},
    )
    assert len(features) >= 23
    assert "Arrivals (Tonnes)" in features
    assert "arrival_lag_1" in features
    assert "is_weekend" in features


def test_insufficient_arrivals_history():
    history = _make_history(1)
    with pytest.raises(ArrivalsFeatureError):
        build_arrivals_features(
            history=history,
            prediction_date=datetime(2025, 1, 2, tzinfo=timezone.utc),
            current_prices={"min_price": 2000, "max_price": 2200, "modal_price": 2100},
        )
