from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

import pandas as pd

from app.ml.registry import model_registry
from app.models.enums import PredictionModelType, RiskLevel


@dataclass
class SpoilageInput:
    temp: float | None = None
    humidity: float | None = None
    light: float | None = None
    co2: float | None = None
    fruit: str | None = None


@dataclass
class SpoilagePredictionOutput:
    spoilage_probability: float
    risk_level: str
    status: str
    error: str | None = None


class SpoilageInputProvider(ABC):
    @abstractmethod
    def get_inputs(self, **kwargs: Any) -> SpoilageInput:
        ...


class WeatherSpoilageInputProvider(SpoilageInputProvider):
    """Maps weather data to spoilage inputs. Light and CO2 must be explicitly provided."""

    def get_inputs(
        self,
        *,
        temperature_c: float | None = None,
        humidity_pct: float | None = None,
        light: float | None = None,
        co2: float | None = None,
        fruit: str | None = None,
    ) -> SpoilageInput:
        return SpoilageInput(
            temp=temperature_c,
            humidity=humidity_pct,
            light=light,
            co2=co2,
            fruit=fruit,
        )


SUPPORTED_FRUITS = {"Banana", "Orange", "Pineapple", "Tomato"}
DEFAULT_OUTDOOR_CO2_PPM = 400.0
DEFAULT_LIGHT_LUX = 500.0


def estimate_light_from_cloud_cover(cloud_cover_pct: float | None) -> float:
    if cloud_cover_pct is None:
        return DEFAULT_LIGHT_LUX
    return round(max(0.0, (100.0 - cloud_cover_pct) * 10.0), 1)


def enrich_spoilage_inputs(
    inputs: SpoilageInput,
    *,
    cloud_cover_pct: float | None = None,
) -> tuple[SpoilageInput, list[str]]:
    """Fill Light/CO₂ when sensors are absent so Model 4 can run on weather-only data."""
    warnings: list[str] = []
    light = inputs.light
    co2 = inputs.co2

    if light is None:
        light = estimate_light_from_cloud_cover(cloud_cover_pct)
        warnings.append("Light estimated from cloud cover (no sensor data).")

    if co2 is None:
        co2 = DEFAULT_OUTDOOR_CO2_PPM
        warnings.append("CO₂ assumed at typical outdoor level (400 ppm).")

    return (
        SpoilageInput(
            temp=inputs.temp,
            humidity=inputs.humidity,
            light=light,
            co2=co2,
            fruit=inputs.fruit,
        ),
        warnings,
    )


def _risk_level(probability: float, thresholds: dict[str, float]) -> str:
    low = thresholds.get("low", thresholds.get("low_prob_threshold", 0.05))
    high = thresholds.get("high", thresholds.get("high_prob_threshold", 0.70))
    if probability >= high:
        return RiskLevel.high.value
    if probability >= low:
        return RiskLevel.medium.value
    return RiskLevel.low.value


def predict_spoilage(inputs: SpoilageInput) -> SpoilagePredictionOutput:
    if inputs.light is None or inputs.co2 is None:
        return SpoilagePredictionOutput(
            spoilage_probability=0,
            risk_level="unknown",
            status="insufficient_environmental_inputs",
            error="Light and CO2 are required but not available from weather API",
        )

    if inputs.temp is None or inputs.humidity is None or not inputs.fruit:
        return SpoilagePredictionOutput(
            spoilage_probability=0,
            risk_level="unknown",
            status="insufficient_environmental_inputs",
            error="Temp, Humidity, and Fruit are required",
        )

    artifact = model_registry.load(PredictionModelType.spoilage)
    if artifact is None:
        return SpoilagePredictionOutput(
            spoilage_probability=0,
            risk_level="unknown",
            status="model_unavailable",
            error="Spoilage model not loaded",
        )

    pipeline = artifact["model_pipeline"]
    thresholds = artifact.get("risk_thresholds", {"low": 0.05, "high": 0.70})

    fruit = inputs.fruit
    if fruit not in SUPPORTED_FRUITS:
        return SpoilagePredictionOutput(
            spoilage_probability=0,
            risk_level="unknown",
            status="unsupported_fruit",
            error=f"Fruit '{fruit}' not in model training set: {SUPPORTED_FRUITS}",
        )

    row: dict[str, Any] = {
        "Temp": inputs.temp,
        "Humidity": inputs.humidity,
        "Light": inputs.light,
        "CO2": inputs.co2,
        "Fruit": fruit,
    }

    X = pd.DataFrame([row])

    try:
        if hasattr(pipeline, "predict_proba"):
            proba = pipeline.predict_proba(X)[0]
            # Bad = 1 is the positive class
            spoilage_prob = float(proba[1]) if len(proba) > 1 else float(proba[0])
        else:
            spoilage_prob = float(pipeline.predict(X)[0])

        return SpoilagePredictionOutput(
            spoilage_probability=round(spoilage_prob, 4),
            risk_level=_risk_level(spoilage_prob, thresholds),
            status="ok",
        )
    except Exception as exc:
        return SpoilagePredictionOutput(
            spoilage_probability=0,
            risk_level="unknown",
            status="error",
            error=str(exc),
        )
