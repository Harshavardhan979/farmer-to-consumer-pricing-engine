from datetime import datetime, timezone

import pytest

from app.features.price_features import PriceFeatureError, PriceObservation, build_price_features


def _make_history(n: int, base_price: float = 2000.0) -> list[PriceObservation]:
    base = datetime(2025, 1, 1, tzinfo=timezone.utc)
    return [
        PriceObservation(
            recorded_at=base.replace(day=i + 1),
            modal_price=base_price + i * 10,
            min_price=base_price + i * 10 - 50,
            max_price=base_price + i * 10 + 50,
        )
        for i in range(n)
    ]


def test_build_price_features_success():
    history = _make_history(5)
    features = build_price_features(
        history=history,
        prediction_date=datetime(2025, 1, 6, tzinfo=timezone.utc),
        state="Karnataka",
        district="Kolar",
        market="Kolar APMC",
        commodity="Tomato",
        variety="Local",
    )
    assert "current_price" in features
    assert "lag_1" in features
    assert features["STATE"] == "Karnataka"
    assert features["Commodity"] == "Tomato"


def test_insufficient_history_raises():
    history = _make_history(1)
    with pytest.raises(PriceFeatureError):
        build_price_features(
            history=history,
            prediction_date=datetime(2025, 1, 2, tzinfo=timezone.utc),
            state="Karnataka",
            district="Kolar",
            market="Kolar APMC",
            commodity="Tomato",
            variety="Local",
        )


def test_empty_history_raises():
    with pytest.raises(PriceFeatureError):
        build_price_features(
            history=[],
            prediction_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
            state="Karnataka",
            district="Kolar",
            market="Kolar APMC",
            commodity="Tomato",
            variety="Local",
        )
