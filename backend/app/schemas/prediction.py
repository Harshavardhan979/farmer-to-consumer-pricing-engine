from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class PricePredictRequest(BaseModel):
    crop_id: int
    market_id: int
    variety: str = ""
    prediction_date: datetime | None = None


class PricePredictResponse(BaseModel):
    predicted_price_inr_per_quintal: float
    predicted_price_inr_per_kg: float
    current_price_inr_per_quintal: float
    status: str
    model_version: str
    warnings: list[str] = []
    error: str | None = None


class ArrivalsPredictRequest(BaseModel):
    crop_id: int
    market_id: int
    prediction_date: datetime | None = None


class ArrivalsPredictResponse(BaseModel):
    predicted_arrivals_tonnes: float
    current_arrivals_tonnes: float
    status: str
    model_version: str
    warnings: list[str] = []
    error: str | None = None


class FreshnessPredictResponse(BaseModel):
    class_name: str
    crop: str
    freshness_state: str
    confidence: float
    probabilities: dict[str, float]
    status: str
    error: str | None = None


class SpoilagePredictRequest(BaseModel):
    temp: float | None = None
    humidity: float | None = None
    light: float | None = None
    co2: float | None = None
    fruit: str | None = None


class SpoilagePredictResponse(BaseModel):
    spoilage_probability: float
    risk_level: str
    status: str
    error: str | None = None
