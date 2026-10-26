from app.services.spoilage_service import (
    SpoilageInput,
    enrich_spoilage_inputs,
    predict_spoilage,
)


def test_spoilage_insufficient_environmental_inputs():
    result = predict_spoilage(
        SpoilageInput(temp=25.0, humidity=60.0, light=None, co2=None, fruit="Tomato")
    )
    assert result.status == "insufficient_environmental_inputs"
    assert result.error is not None


def test_spoilage_with_weather_estimates():
    inputs, warnings = enrich_spoilage_inputs(
        SpoilageInput(temp=25.0, humidity=60.0, light=None, co2=None, fruit="Tomato"),
        cloud_cover_pct=40.0,
    )
    assert warnings
    result = predict_spoilage(inputs)
    assert result.status == "ok"


def test_spoilage_with_all_inputs():
    result = predict_spoilage(
        SpoilageInput(temp=25.0, humidity=60.0, light=500.0, co2=400.0, fruit="Tomato")
    )
    assert result.status == "ok"
    assert 0 <= result.spoilage_probability <= 1
    assert result.risk_level in ("low", "medium", "high")
